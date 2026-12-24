"""Verify the chat delivery against both local proofs without any transmission."""
from hands import *
def verify():
 result=load(D/'checks/receipt.json')
 need(result['ok'] and result['persisted'] and result['delivered'])
 need(result['task_id']=='e9f31218ac59de8a' and len(result['attachments'])==2)
 for a,p in zip(result['attachments'],[N/'first/Hypertext-Folding-Guide-03.pdf',D/'hands01/Hypertext-Hand-A.pdf'],strict=True):
  h=sha(p)
  need(a['original_path']==str(p) and a['state']=='delivered' and a['persisted'])
  need(a['sha256']==h and a['artifact_id']=='sha256:'+h)
  alternate=Path('/home/cap/.hermit/primes/cap/prime-media')/('sha256-'+h+'.pdf')
  need(str(alternate)==a['path']==a['content_ref'])
  need(sha(alternate)==h and alternate.stat().st_size==a['size_bytes']==p.stat().st_size)
  print('Dashboard file equals source',p.name,h[:16],p.stat().st_size)
if __name__=='__main__':verify()
