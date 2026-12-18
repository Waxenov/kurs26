"""Optional, local-only import of one selected text branch from a supplied JSON file."""
import json,sys
from pathlib import Path
if len(sys.argv)!=3:
    raise SystemExit('Usage: python tools/import_chat.py <conversations.json> "<exact title or conversation id>"')
rows=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
if isinstance(rows,dict):
    rows=rows.get('conversations',[rows])
match=[x for x in rows if isinstance(x,dict) and sys.argv[2] and sys.argv[2] in [x.get('title'),x.get('id'),x.get('conversation_id')]]
if len(match)!=1: raise SystemExit('Choose exactly one conversation by title or id. Matches: '+str(len(match)))
chat=match[0];tree=chat.get('mapping') or {};ptr=chat.get('current_node');seen=set();parts=[]
while ptr:
    if ptr in seen or ptr not in tree:raise SystemExit('Invalid or incomplete branch')
    seen.add(ptr);node=tree[ptr];ptr=node.get('parent')
    msg=node.get('message') or {};role=(msg.get('author') or {}).get('role')
    if role not in ('user','assistant') or (msg.get('metadata') or {}).get('is_visually_hidden_from_conversation'):continue
    if msg.get('recipient') not in ('all',None) or msg.get('channel') not in (None,'final','commentary'):continue
    content=msg.get('content') or {}
    if content.get('content_type') not in ('text','multimodal_text'):continue
    text='\n'.join(v for v in content.get('parts',[]) if isinstance(v,str))
    if text.strip():parts.append('## '+role+'\n\n'+text)
if not parts:raise SystemExit('No visible text in this export format')
out=Path(__file__).resolve().parents[1]/'history/CHAT_TEXT.md'
with out.open('x',encoding='utf-8') as fp:
    fp.write('# '+str(chat.get('title',''))+'\n\n'+'\n\n'.join(reversed(parts))+'\n')
print(out, len(parts),'messages')
