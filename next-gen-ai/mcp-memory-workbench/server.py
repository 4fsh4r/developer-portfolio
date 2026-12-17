"""Local SQLite knowledge vault exposed as MCP tools. Run: python server.py."""
import sqlite3
from pathlib import Path
from mcp.server.fastmcp import FastMCP
DB=Path(__file__).with_name("memory.db")
mcp=FastMCP("ContextVault — Local Knowledge Tools")
def connect():
    db=sqlite3.connect(DB);db.row_factory=sqlite3.Row
    db.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,title TEXT NOT NULL,body TEXT NOT NULL,tags TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(title,body,tags,content='notes',content_rowid='id')")
    db.execute("""CREATE TRIGGER IF NOT EXISTS notes_ai AFTER INSERT ON notes BEGIN INSERT INTO notes_fts(rowid,title,body,tags) VALUES(new.id,new.title,new.body,new.tags); END""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS notes_ad AFTER DELETE ON notes BEGIN INSERT INTO notes_fts(notes_fts,rowid,title,body,tags) VALUES('delete',old.id,old.title,old.body,old.tags); END""")
    db.commit();return db
@mcp.tool()
def add_note(title:str,body:str,tags:str="")->dict:
    """Save a note to the local knowledge vault."""
    if not title.strip() or not body.strip():return {"ok":False,"error":"Title and body are required."}
    if len(title)>180 or len(body)>12000:return {"ok":False,"error":"Input exceeds size limit."}
    with connect() as db:
        cur=db.execute("INSERT INTO notes(title,body,tags) VALUES(?,?,?)",(title.strip(),body.strip(),tags[:500]))
        return {"ok":True,"id":cur.lastrowid,"title":title}
@mcp.tool()
def search_notes(query:str,limit:int=5)->list:
    """Search saved notes using SQLite full-text search; returns source titles and excerpts."""
    limit=max(1,min(limit,10))
    if not query.strip():return []
    safe=" ".join('"'+w.replace('"','')+'"' for w in query.split()[:12] if w.strip())
    try:
        with connect() as db:
            rows=db.execute("SELECT n.id,n.title,n.body,n.tags FROM notes_fts JOIN notes n ON n.id=notes_fts.rowid WHERE notes_fts MATCH ? ORDER BY bm25(notes_fts) LIMIT ?",(safe,limit)).fetchall()
        return [{"id":r["id"],"title":r["title"],"excerpt":r["body"][:700],"tags":r["tags"]} for r in rows]
    except sqlite3.OperationalError:return []
@mcp.tool()
def get_note(note_id:int)->dict:
    """Fetch one note by integer ID."""
    with connect() as db:
        row=db.execute("SELECT id,title,body,tags,created_at FROM notes WHERE id=?",(note_id,)).fetchone()
    return dict(row) if row else {"error":"Note not found"}
@mcp.tool()
def list_notes(limit:int=20)->list:
    """List note metadata without returning full note bodies."""
    with connect() as db:
        rows=db.execute("SELECT id,title,tags,created_at FROM notes ORDER BY id DESC LIMIT ?",(max(1,min(limit,50)),)).fetchall()
    return [dict(r) for r in rows]
@mcp.tool()
def delete_note(note_id:int,confirm:bool=False)->dict:
    """Delete a note only when confirm=true. This operation is irreversible."""
    if not confirm:return {"deleted":False,"requires_confirmation":True}
    with connect() as db:cur=db.execute("DELETE FROM notes WHERE id=?",(note_id,))
    return {"deleted":cur.rowcount>0,"id":note_id}
@mcp.resource("vault://overview")
def overview()->str:
    """Describe the local knowledge vault and available operations."""
    with connect() as db:count=db.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    return f"Local SQLite knowledge vault. Stored notes: {count}. Tools: add_note, search_notes, get_note, list_notes, delete_note (requires confirmation)."
if __name__=="__main__":
    connect().close()
    mcp.run()
