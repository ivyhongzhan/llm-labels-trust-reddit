"""Reproduce and verify the release using the three original source files.
Usage: python3 run_all.py /absolute/path/to/source_files
"""
import hashlib
import subprocess
import sys
from pathlib import Path

root=Path(__file__).resolve().parent
source=Path(sys.argv[1]).resolve()
for line in (root/'input-checksums.txt').read_text().splitlines():
 name,size,checksum=line.split()
 data=(source/name).read_bytes()
 assert len(data)==int(size) and 'md5:'+hashlib.md5(data).hexdigest()==checksum,name
print('Source checksums verified',flush=True)

steps=[['step1_compute_metrics.py',str(source)],['human_gate.py',str(source)],['complete_missing_details.py',str(source),str(root/'inputs')],['finish_verification.py',str(source)],['verify_existing_tables.py'],['verify_reported_results.py'],['step2_plot_figures.py']]
with (root/'release-run.log').open('w') as log:
 for step in steps:
  print('Running',step[0],flush=True)
  log.write('\nRunning '+step[0]+'\n');log.flush()
  subprocess.run([sys.executable,*step],cwd=root,stdout=log,stderr=subprocess.STDOUT,check=True)
print('All reproduction and verification steps completed')
