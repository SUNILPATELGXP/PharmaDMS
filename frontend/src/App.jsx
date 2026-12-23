import { useEffect, useMemo, useState } from "react";
import { Link, NavLink, Navigate, Route, Routes, useLocation, useNavigate, useParams } from "react-router-dom";
import {
  Activity, AlertCircle, Archive, ArrowLeft, Bell, Check, CheckCircle2,
  ChevronDown, ClipboardList, Download, FilePlus2, FileText, FolderOpen,
  LayoutDashboard, LogOut, Menu, MessageSquare, Paperclip, Plus, Search,
  Settings, ShieldCheck, Trash2, UploadCloud, Users, X, Building2, RefreshCw
} from "lucide-react";
import api, { errorMessage } from "./services/api";
import { useAuth } from "./context/AuthContext";

const normalizeRole = (value) => String(value?.name || value || "").trim().toLowerCase();

const roleOptions = [
  { id: 1, name: "Admin" },
  { id: 2, name: "Initiator" },
  { id: 3, name: "HOD" },
  { id: 4, name: "QA" },
];

function Button({ children, variant = "primary", className = "", ...props }) {
  return <button className={`btn btn-${variant} ${className}`} {...props}>{children}</button>;
}
function Spinner() { return <div className="spinner-wrap"><span className="spinner" /></div>; }
function Status({ value }) {
  const key = (value || "unknown").toLowerCase().replaceAll(" ", "-");
  return <span className={`status status-${key}`}>{value || "Unknown"}</span>;
}
function Empty({ title = "No records found", text = "Records will appear here when available." }) {
  return <div className="empty"><FolderOpen size={28}/><b>{title}</b><span>{text}</span></div>;
}
function Field({ label, children }) {
  return <label className="field"><span>{label}</span>{children}</label>;
}
function Modal({ title, onClose, children, wide = false }) {
  return <div className="modal-backdrop" onMouseDown={onClose}><section className={`modal ${wide ? "modal-wide" : ""}`} onMouseDown={e => e.stopPropagation()}>
    <div className="modal-head"><h3>{title}</h3><button className="icon-btn" onClick={onClose}><X size={18}/></button></div>{children}
  </section></div>;
}

function Login() {
  const { login, user } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => { if (user) navigate("/", { replace: true }); }, [user, navigate]);
  const submit = async e => {
    e.preventDefault(); setError(""); setBusy(true);
    try { await login(email, password); navigate("/", { replace: true }); }
    catch (err) { setError(errorMessage(err)); }
    finally { setBusy(false); }
  };
  return <div className="login-screen">
    <div className="login-art">
      <div className="brand brand-light"><div className="brand-mark">P</div><span>Pharma<span className="brand-thin">DMS</span></span></div>
      <div className="login-art-copy"><span className="eyebrow">DOCUMENT CONTROL PLATFORM</span><h1>Quality starts with<br/><em>control.</em></h1><p>Manage controlled documents, streamline approvals and maintain a clear compliance trail.</p></div>
      <div className="art-card"><ShieldCheck size={20}/><div><b>Controlled. Reviewed. Approved.</b><small>One secure workspace for your quality documents.</small></div></div>
      <div className="login-foot">PHARMADMS · DOCUMENT MANAGEMENT SYSTEM</div>
    </div>
    <div className="login-panel"><form className="login-form" onSubmit={submit}>
      <div className="mobile-brand brand"><div className="brand-mark">P</div><span>Pharma<span className="brand-thin">DMS</span></span></div>
      <span className="eyebrow">WELCOME BACK</span><h2>Sign in to your account</h2><p className="muted">Enter your credentials to access your workspace.</p>
      {error && <div className="alert alert-error"><AlertCircle size={17}/>{error}</div>}
      <Field label="Email address"><input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="name@company.com" required autoComplete="username"/></Field>
      <Field label="Password"><input type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="Enter your password" required autoComplete="current-password"/></Field>
      <Button disabled={busy} className="login-submit">{busy ? "Signing in..." : "Sign in"} <span>→</span></Button>
      <div className="login-note"><ShieldCheck size={15}/> Secure access for authorized personnel only</div>
    </form></div>
  </div>;
}

function Shell({ children }) {
  const { user, logout } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const role = normalizeRole(user?.role);
  const nav = [
    { to: "/", label: "Overview", icon: LayoutDashboard, roles: ["admin","initiator","hod","qa"] },
    { to: "/documents", label: "Documents", icon: FileText, roles: ["admin","initiator","hod","qa"] },
    { to: "/approvals", label: "My Approvals", icon: ClipboardList, roles: ["hod","qa"] },
    { to: "/users", label: "User Management", icon: Users, roles: ["admin"] },
    { to: "/departments", label: "Departments", icon: Building2, roles: ["admin"] },
  ].filter(x => x.roles.includes(role));
  const pageTitle = nav.find(x => x.to === location.pathname)?.label || (location.pathname.includes("/documents/") ? "Document details" : "Workspace");
  return <div className="app-shell">
    {mobileOpen && <div className="mobile-overlay" onClick={()=>setMobileOpen(false)}/>}
    <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>
      <Link to="/" className="brand"><div className="brand-mark">P</div><span>Pharma<span className="brand-thin">DMS</span></span></Link>
      <div className="workspace-label">WORKSPACE</div>
      <nav className="side-nav">{nav.map(item=><NavLink key={item.to} to={item.to} end={item.to==="/"} onClick={()=>setMobileOpen(false)} className={({isActive})=>`nav-link ${isActive?"active":""}`}><item.icon size={18}/><span>{item.label}</span></NavLink>)}</nav>
      <div className="sidebar-bottom">
        <div className="sidebar-secure"><ShieldCheck size={18}/><div><b>Compliance workspace</b><small>Access controlled</small></div></div>
        <div className="profile-row"><div className="avatar">{user?.name?.slice(0,1)?.toUpperCase()}</div><div className="profile-meta"><b>{user?.name}</b><small>{user?.role}</small></div><button className="icon-btn logout-btn" title="Logout" onClick={logout}><LogOut size={17}/></button></div>
      </div>
    </aside>
    <main className="main-area">
      <header className="topbar"><div className="topbar-left"><button className="icon-btn mobile-menu" onClick={()=>setMobileOpen(!mobileOpen)}><Menu/></button><div><div className="breadcrumb">PharmaDMS <span>/</span> {pageTitle}</div><div className="topbar-title">{pageTitle}</div></div></div><div className="topbar-right"><span className="online-dot"/> <span className="muted small-hide">System workspace</span><div className="topbar-avatar">{user?.name?.slice(0,1)?.toUpperCase()}</div></div></header>
      <div className="page-content">{children}</div>
      <footer className="footer">PharmaDMS <span>·</span> Document Management System <span className="footer-right">Controlled document workspace</span></footer>
    </main>
  </div>;
}

function Protected({ children, roles }) {
  const { user, loading } = useAuth();
  if (loading) return <Spinner/>;
  if (!user) return <Navigate to="/login" replace/>;
  if (roles && !roles.map(normalizeRole).includes(normalizeRole(user.role))) return <Navigate to="/" replace/>;
  return children;
}

function PageHeading({ eyebrow, title, subtitle, action }) {
  return <div className="page-heading"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p></div>{action}</div>;
}

function Dashboard() {
  const { user } = useAuth();
  const [docs,setDocs] = useState([]);
  const [users,setUsers] = useState([]);
  const [departments,setDepartments] = useState([]);
  const [loading,setLoading] = useState(true);
  const [error,setError] = useState("");
  const role=normalizeRole(user.role);
  const load=async()=>{setLoading(true);setError("");try{
    const [d,u,dep]=await Promise.all([
      api.get("/documents"),
      role==="admin"?api.get("/admin/users"):Promise.resolve({data:[]}),
      role==="admin"?api.get("/admin/departments"):Promise.resolve({data:[]})
    ]);
    setDocs(d.data);setUsers(u.data);setDepartments(dep.data);
  }catch(e){setError(errorMessage(e));}finally{setLoading(false);}};
  useEffect(()=>{load();},[]);
  const count=(s)=>docs.filter(d=>d.status===s).length;
  const stats=[
    {label:"Total documents",value:docs.length,icon:FileText,tone:"blue"},
    {label:"Draft documents",value:count("Draft"),icon:FilePlus2,tone:"violet"},
    {label:"Pending review",value:docs.filter(d=>["Pending HOD","Pending QA"].includes(d.status)).length,icon:ClipboardList,tone:"amber"},
    {label:"Effective SOPs",value:count("Effective"),icon:ShieldCheck,tone:"green"},
  ];
  const recent=docs.slice(0,6);
  return <><PageHeading eyebrow={`GOOD DAY, ${user.name.toUpperCase()}`} title="Workspace overview" subtitle="Here's what's happening across your document control workspace." action={<Button onClick={load} variant="secondary"><RefreshCw size={16}/> Refresh</Button>}/>
    {error&&<div className="alert alert-error"><AlertCircle size={17}/>{error}</div>}
    {loading?<Spinner/>:<>
      <div className="stat-grid">{stats.map(s=><div className="stat-card" key={s.label}><div className={`stat-icon ${s.tone}`}><s.icon size={19}/></div><div className="stat-label">{s.label}</div><div className="stat-value">{s.value}</div><div className="stat-foot">Current workspace</div></div>)}</div>
      {role==="admin"&&<div className="stat-grid stat-grid-admin"><div className="mini-stat"><Users/><div><b>{users.length}</b><span>Active user records</span></div></div><div className="mini-stat"><Building2/><div><b>{departments.length}</b><span>Departments</span></div></div></div>}
      <div className="section-head"><div><h2>Recent documents</h2><p>Latest documents in your workspace</p></div><Link className="text-link" to="/documents">View all documents →</Link></div>
      {recent.length===0?<Empty title="No documents yet" text="Create your first controlled document to get started."/>:<DocumentTable documents={recent}/>}
      <div className="dashboard-note"><div className="note-icon"><ShieldCheck/></div><div><b>Maintain document compliance</b><p>Use the workflow to route controlled documents through HOD and QA review before they become effective.</p></div></div>
    </>}
  </>;
}

function DocumentTable({ documents }) {
  return <div className="table-wrap"><table><thead><tr><th>Document</th><th>Document number</th><th>Type</th><th>Version</th><th>Status</th><th></th></tr></thead><tbody>{documents.map(d=><tr key={d.id}><td><Link className="doc-title" to={`/documents/${d.id}`}>{d.title}</Link><small className="table-sub">{d.description || "No description"}</small></td><td className="mono">{d.document_number}</td><td>{d.document_type}</td><td>v{d.current_version}</td><td><Status value={d.status}/></td><td><Link className="row-action" to={`/documents/${d.id}`}>View <span>→</span></Link></td></tr>)}</tbody></table></div>;
}

function Documents() {
  const {user}=useAuth();
  const [docs,setDocs]=useState([]);
  const [loading,setLoading]=useState(true);
  const [error,setError]=useState("");
  const [search,setSearch]=useState("");
  const [status,setStatus]=useState("All");
  const [showForm,setShowForm]=useState(false);
  const [form,setForm]=useState({title:"",description:"",document_type:"SOP"});
  const [saving,setSaving]=useState(false);
  const canCreate=["Admin","Initiator"].includes(user.role);
  const load=async()=>{setLoading(true);try{const {data}=await api.get("/documents");setDocs(data);setError("");}catch(e){setError(errorMessage(e));}finally{setLoading(false);}};
  useEffect(()=>{load();},[]);
  const filtered=docs.filter(d=>(status==="All"||d.status===status)&&`${d.title} ${d.document_number} ${d.document_type}`.toLowerCase().includes(search.toLowerCase()));
  const create=async e=>{e.preventDefault();setSaving(true);try{const {data}=await api.post("/documents",form);setShowForm(false);setForm({title:"",description:"",document_type:"SOP"});await load();window.location.href=`/documents/${data.id}`;}catch(err){setError(errorMessage(err));}finally{setSaving(false);}};
  return <><PageHeading eyebrow="DOCUMENT CONTROL" title="Documents" subtitle="Create, track and manage controlled documents." action={canCreate&&<Button onClick={()=>setShowForm(true)}><Plus size={17}/> New document</Button>}/>
    {error&&<div className="alert alert-error"><AlertCircle size={17}/>{error}</div>}
    <div className="toolbar"><div className="search-box"><Search size={17}/><input placeholder="Search title, number or type..." value={search} onChange={e=>setSearch(e.target.value)}/></div><select className="filter-select" value={status} onChange={e=>setStatus(e.target.value)}><option>All</option>{["Draft","Pending HOD","Pending QA","Returned to Initiator","Effective","Obsolete"].map(s=><option key={s}>{s}</option>)}</select><Button variant="secondary" onClick={load}><RefreshCw size={16}/></Button></div>
    {loading?<Spinner/>:filtered.length?<DocumentTable documents={filtered}/>:<Empty title="No matching documents" text="Try changing your search or status filter."/>}
    {showForm&&<Modal title="Create new document" onClose={()=>setShowForm(false)}><form className="form-stack" onSubmit={create}><Field label="Document title"><input required minLength="3" value={form.title} onChange={e=>setForm({...form,title:e.target.value})} placeholder="e.g. Equipment Cleaning SOP"/></Field><Field label="Document type"><select value={form.document_type} onChange={e=>setForm({...form,document_type:e.target.value})}><option>SOP</option><option>Policy</option><option>Work Instruction</option><option>Form</option><option>Protocol</option></select></Field><Field label="Description"><textarea rows="3" value={form.description} onChange={e=>setForm({...form,description:e.target.value})} placeholder="Brief document description"/></Field><div className="modal-actions"><Button variant="secondary" type="button" onClick={()=>setShowForm(false)}>Cancel</Button><Button disabled={saving}>{saving?"Creating...":"Create draft"}</Button></div></form></Modal>}
  </>;
}

function DocumentDetail() {
  const {id}=useParams(); const {user}=useAuth(); const navigate=useNavigate();
  const [doc,setDoc]=useState(null); const [workflow,setWorkflow]=useState([]); const [attachments,setAttachments]=useState([]); const [comments,setComments]=useState([]); const [audit,setAudit]=useState([]);
  const [loading,setLoading]=useState(true); const [error,setError]=useState(""); const [remarks,setRemarks]=useState(""); const [comment,setComment]=useState(""); const [file,setFile]=useState(null); const [busy,setBusy]=useState(false); const [edit,setEdit]=useState(false); const [editForm,setEditForm]=useState({});
  const load=async()=>{setLoading(true);setError("");try{
    const [d,w,a,c,l]=await Promise.all([
      api.get(`/documents/${id}`),api.get(`/documents/${id}/workflow`),
      api.get(`/documents/${id}/attachments`),api.get(`/documents/${id}/comments`),
      api.get(`/documents/${id}/audit-logs`)
    ]);
    setDoc(d.data);setEditForm({title:d.data.title,description:d.data.description||"",document_type:d.data.document_type});
    setWorkflow(w.data);setAttachments(a.data);setComments(c.data);setAudit(l.data);
  }catch(e){setError(errorMessage(e));}finally{setLoading(false);}};
  useEffect(()=>{load();},[id]);
  if(loading)return <Spinner/>;
  if(!doc)return <><Button variant="secondary" onClick={()=>navigate("/documents")}><ArrowLeft size={16}/> Back</Button><div className="alert alert-error">{error||"Document not found"}</div></>;
  const isOwner=doc.created_by===user.id;
  const canEdit=["admin","initiator"].includes(normalizeRole(user.role))&&doc.status==="Draft"&&(normalizeRole(user.role)==="admin"||isOwner);
  const latest=workflow[workflow.length-1];
  const assigned=latest?.assigned_to===user.id;
  const doAction=async(path,payload={})=>{setBusy(true);setError("");try{await api.post(`/documents/${id}/${path}`,payload);setRemarks("");await load();}catch(e){setError(errorMessage(e));}finally{setBusy(false);}};
  const saveEdit=async e=>{e.preventDefault();setBusy(true);try{await api.put(`/documents/${id}`,editForm);setEdit(false);await load();}catch(e){setError(errorMessage(e));}finally{setBusy(false);}};
  const upload=async e=>{e.preventDefault();if(!file)return;const fd=new FormData();fd.append("file",file);setBusy(true);try{await api.post(`/documents/${id}/attachments`,fd);setFile(null);e.target.reset();await load();}catch(e){setError(errorMessage(e));}finally{setBusy(false);}};
  const addComment=async e=>{e.preventDefault();if(!comment.trim())return;setBusy(true);try{await api.post(`/documents/${id}/comments`,{comment});setComment("");await load();}catch(e){setError(errorMessage(e));}finally{setBusy(false);}};
  const download=async(url,name)=>{try{const res=await api.get(url,{responseType:"blob"});const href=URL.createObjectURL(res.data);const a=document.createElement("a");a.href=href;a.download=name;a.click();URL.revokeObjectURL(href);}catch(e){setError(errorMessage(e));}};
  const removeAttachment=async aid=>{if(!confirm("Delete this attachment?"))return;try{await api.delete(`/attachments/${aid}`);await load();}catch(e){setError(errorMessage(e));}};
  return <><div className="detail-back"><button className="back-link" onClick={()=>navigate("/documents")}><ArrowLeft size={16}/> All documents</button></div>
    <div className="detail-heading"><div><div className="eyebrow">{doc.document_number}</div><h1>{doc.title}</h1><div className="detail-meta"><span>{doc.document_type}</span><span>Version {doc.current_version}</span><Status value={doc.status}/></div></div><div className="detail-actions">{doc.status==="Effective"&&<Button variant="secondary" onClick={()=>download(`/documents/${id}/sop-pdf`,`${doc.document_number}.pdf`)}><Download size={16}/> SOP PDF</Button>}{canEdit&&<Button variant="secondary" onClick={()=>setEdit(true)}>Edit draft</Button>}{normalizeRole(user.role)==="initiator"&&isOwner&&["Draft","Returned to Initiator"].includes(doc.status)&&<Button disabled={busy} onClick={()=>doAction("submit")}><CheckCircle2 size={16}/> Submit for review</Button>}</div></div>
    {error&&<div className="alert alert-error"><AlertCircle size={17}/>{error}</div>}
    <div className="detail-grid"><div className="detail-main">
      <section className="panel"><div className="panel-head"><h3>Document information</h3><span className="panel-kicker">OVERVIEW</span></div><div className="info-grid"><div><small>Document number</small><b className="mono">{doc.document_number}</b></div><div><small>Document type</small><b>{doc.document_type}</b></div><div><small>Current version</small><b>v{doc.current_version}</b></div><div><small>Created by user ID</small><b>#{doc.created_by}</b></div></div><div className="description-block"><small>Description</small><p>{doc.description||"No description has been provided."}</p></div></section>
      <section className="panel"><div className="panel-head"><h3><Paperclip size={17}/> Attachments</h3><span className="panel-kicker">{attachments.length} FILES</span></div><form className="upload-row" onSubmit={upload}><label className="file-picker"><UploadCloud size={18}/><span>{file?file.name:"Choose PDF, DOC or DOCX (max 10 MB)"}</span><input type="file" accept=".pdf,.doc,.docx" onChange={e=>setFile(e.target.files[0])}/></label><Button disabled={!file||busy}><UploadCloud size={16}/> Upload</Button></form>
        {attachments.length===0?<div className="inline-empty">No attachments uploaded yet.</div>:<div className="attachment-list">{attachments.map(a=><div className="attachment-item" key={a.id}><div className="file-icon"><FileText size={18}/></div><div className="attachment-meta"><b>{a.file_name}</b><small>{a.file_type||"Document file"} · Uploaded by user #{a.uploaded_by}</small></div><button className="icon-btn" title="Download" onClick={()=>download(`/attachments/${a.id}/download`,a.file_name)}><Download size={17}/></button>{(normalizeRole(user.role)==="admin"||a.uploaded_by===user.id)&&<button className="icon-btn danger-icon" title="Delete" onClick={()=>removeAttachment(a.id)}><Trash2 size={16}/></button>}</div>)}</div>}
      </section>
      <section className="panel"><div className="panel-head"><h3><MessageSquare size={17}/> Discussion</h3><span className="panel-kicker">{comments.length} COMMENTS</span></div><form className="comment-form" onSubmit={addComment}><textarea rows="2" value={comment} onChange={e=>setComment(e.target.value)} placeholder="Add a comment or review note..."/><div className="comment-submit"><span className="muted small">Visible to users with document access</span><Button disabled={!comment.trim()||busy}><MessageSquare size={15}/> Add comment</Button></div></form>
        {comments.length===0?<div className="inline-empty">No comments yet.</div>:<div className="comment-list">{comments.map(c=><div className="comment-item" key={c.id}><div className="avatar avatar-small">{c.user_name?.slice(0,1)?.toUpperCase()}</div><div><b>{c.user_name}</b><p>{c.comment}</p></div></div>)}</div>}
      </section>
    </div><div className="detail-side">
      {(normalizeRole(user.role)==="hod"&&doc.status==="Pending HOD"&&assigned)||(normalizeRole(user.role)==="qa"&&doc.status==="Pending QA"&&assigned)?<section className="panel review-panel"><div className="panel-head"><h3>Review action</h3><span className="panel-kicker">YOUR TASK</span></div><p className="muted">Review the document and provide remarks before taking action.</p><Field label="Review remarks"><textarea rows="3" value={remarks} onChange={e=>setRemarks(e.target.value)} placeholder="Enter review comments..."/></Field><div className="review-buttons">{normalizeRole(user.role)==="hod"?<><Button disabled={busy} onClick={()=>doAction("hod-review",{action:"return",remarks})} variant="secondary">Return to Initiator</Button><Button disabled={busy} onClick={()=>doAction("hod-review",{action:"forward",remarks})}>Forward to QA <span>→</span></Button></>:<><Button disabled={busy} onClick={()=>doAction("qa-review",{action:"return",remarks})} variant="secondary">Return to Initiator</Button><Button disabled={busy} onClick={()=>doAction("qa-review",{action:"forward",remarks})}><Check size={16}/> Approve SOP</Button></>}</div></section>:null}
      <section className="panel"><div className="panel-head"><h3><Activity size={17}/> Workflow history</h3></div>{workflow.length===0?<div className="inline-empty">No workflow activity yet.</div>:<div className="timeline">{workflow.map((w,i)=><div className="timeline-item" key={w.id}><div className="timeline-dot">{i===workflow.length-1?<CheckCircle2 size={14}/>:<span/>}</div><div><b>{w.stage} · {w.action}</b><small>Assigned user #{w.assigned_to}</small>{w.remarks&&<p>{w.remarks}</p>}</div></div>)}</div>}</section>
      <section className="panel"><div className="panel-head"><h3><Archive size={17}/> Audit trail</h3></div>{audit.length===0?<div className="inline-empty">No audit entries yet.</div>:<div className="audit-list">{audit.map(a=><div className="audit-item" key={a.id}><b>{a.action.replaceAll("_"," ")}</b><small>User #{a.user_id??"System"}</small><p>{a.description}</p></div>)}</div>}</section>
    </div></div>
    {edit&&<Modal title="Edit document draft" onClose={()=>setEdit(false)}><form className="form-stack" onSubmit={saveEdit}><Field label="Document title"><input required minLength="3" value={editForm.title} onChange={e=>setEditForm({...editForm,title:e.target.value})}/></Field><Field label="Document type"><select value={editForm.document_type} onChange={e=>setEditForm({...editForm,document_type:e.target.value})}><option>SOP</option><option>Policy</option><option>Work Instruction</option><option>Form</option><option>Protocol</option></select></Field><Field label="Description"><textarea rows="3" value={editForm.description} onChange={e=>setEditForm({...editForm,description:e.target.value})}/></Field><div className="modal-actions"><Button variant="secondary" type="button" onClick={()=>setEdit(false)}>Cancel</Button><Button disabled={busy}>Save changes</Button></div></form></Modal>}
  </>;
}

function Approvals() {
  const {user}=useAuth(); const [docs,setDocs]=useState([]); const [loading,setLoading]=useState(true); const [error,setError]=useState("");
  const load=async()=>{setLoading(true);try{const {data}=await api.get("/documents");const pending=data.filter(d=>d.status===(normalizeRole(user.role)==="hod"?"Pending HOD":"Pending QA"));const assigned=await Promise.all(pending.map(async d=>{try{const res=await api.get(`/documents/${d.id}/workflow`);return res.data.at(-1)?.assigned_to===user.id?d:null;}catch{return null;}}));setDocs(assigned.filter(Boolean));}catch(e){setError(errorMessage(e));}finally{setLoading(false);}};
  useEffect(()=>{load();},[]);
  return <><PageHeading eyebrow="DOCUMENT WORKFLOW" title="My approvals" subtitle={`Documents currently waiting for ${user.role} review.`} action={<Button variant="secondary" onClick={load}><RefreshCw size={16}/> Refresh</Button>}/>{error&&<div className="alert alert-error">{error}</div>}{loading?<Spinner/>:docs.length?<DocumentTable documents={docs}/>:<Empty title="You're all caught up" text="There are no documents waiting for your review right now."/>}</>;
}

function UsersPage() {
  const [users,setUsers]=useState([]);const [departments,setDepartments]=useState([]);const [roles,setRoles]=useState([]);const [loading,setLoading]=useState(true);const [error,setError]=useState("");const [modal,setModal]=useState(false);const [editing,setEditing]=useState(null);const [busy,setBusy]=useState(false);
  const blank={name:"",email:"",password:"",role_id:"2",department_id:""};
  const [form,setForm]=useState(blank);
  const load=async()=>{setLoading(true);try{const [u,d,r]=await Promise.all([api.get("/admin/users"),api.get("/admin/departments"),api.get("/admin/users/roles")]);setUsers(u.data);setDepartments(d.data);setRoles(r.data);setError("");}catch(e){setError(errorMessage(e));}finally{setLoading(false);}};
  useEffect(()=>{load();},[]);
  const openCreate=()=>{setEditing(null);setForm({...blank,role_id:String(roles.find(r=>r.name==="Initiator")?.id||roles[0]?.id||"")});setModal(true);};
  const openEdit=u=>{setEditing(u);setForm({name:u.name,email:u.email,password:"",role_id:String(roles.find(r=>r.name===u.role)?.id||roles[0]?.id||""),department_id:u.department?String(departments.find(d=>d.name===u.department)?.id||""):""});setModal(true);};
  const save=async e=>{e.preventDefault();setBusy(true);setError("");const payload={name:form.name,email:form.email,role_id:Number(form.role_id),department_id:form.department_id?Number(form.department_id):null};try{if(editing)await api.put(`/admin/users/${editing.id}`,payload);else await api.post("/admin/users",{...payload,password:form.password});setModal(false);await load();}catch(e){setError(errorMessage(e));}finally{setBusy(false);}};
  const toggle=async u=>{try{await api.patch(`/admin/users/${u.id}/status`,{is_active:!u.is_active});await load();}catch(e){setError(errorMessage(e));}};
  return <><PageHeading eyebrow="ADMINISTRATION" title="User management" subtitle="Create users and manage access to PharmaDMS." action={<Button onClick={openCreate}><Plus size={17}/> Add user</Button>}/>{error&&<div className="alert alert-error">{error}</div>}{loading?<Spinner/>:<div className="table-wrap"><table><thead><tr><th>User</th><th>Role</th><th>Department</th><th>Status</th><th>Actions</th></tr></thead><tbody>{users.map(u=><tr key={u.id}><td><div className="user-cell"><div className="avatar avatar-small">{u.name.slice(0,1)}</div><div><b>{u.name}</b><small className="table-sub">{u.email}</small></div></div></td><td>{u.role}</td><td>{u.department||"—"}</td><td><Status value={u.is_active?"Active":"Inactive"}/></td><td><div className="table-actions"><button className="text-action" onClick={()=>openEdit(u)}>Edit</button><button className={`text-action ${u.is_active?"text-danger":""}`} onClick={()=>toggle(u)}>{u.is_active?"Deactivate":"Activate"}</button></div></td></tr>)}</tbody></table></div>}
    {modal&&<Modal title={editing?"Edit user":"Create user"} onClose={()=>setModal(false)}><form className="form-stack" onSubmit={save}><Field label="Full name"><input required minLength="2" value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/></Field><Field label="Email"><input required type="email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})}/></Field>{!editing&&<Field label="Temporary password"><input required minLength="8" type="password" value={form.password} onChange={e=>setForm({...form,password:e.target.value})}/></Field>}<Field label="Role"><select value={form.role_id} onChange={e=>setForm({...form,role_id:e.target.value})}>{roles.map(r=><option key={r.id} value={r.id}>{r.name}</option>)}</select></Field><Field label="Department"><select value={form.department_id} onChange={e=>setForm({...form,department_id:e.target.value})}><option value="">No department</option>{departments.map(d=><option key={d.id} value={d.id}>{d.name}</option>)}</select></Field><div className="modal-actions"><Button variant="secondary" type="button" onClick={()=>setModal(false)}>Cancel</Button><Button disabled={busy}>{busy?"Saving...":"Save user"}</Button></div></form></Modal>}
  </>;
}

function Departments() {
  const [items,setItems]=useState([]);const [loading,setLoading]=useState(true);const [error,setError]=useState("");const [modal,setModal]=useState(false);const [editing,setEditing]=useState(null);const [form,setForm]=useState({name:"",description:""});const [busy,setBusy]=useState(false);
  const load=async()=>{setLoading(true);try{const {data}=await api.get("/admin/departments");setItems(data);setError("");}catch(e){setError(errorMessage(e));}finally{setLoading(false);}};useEffect(()=>{load();},[]);
  const open=item=>{setEditing(item||null);setForm(item?{name:item.name,description:item.description||""}:{name:"",description:""});setModal(true);};
  const save=async e=>{e.preventDefault();setBusy(true);try{if(editing)await api.put(`/admin/departments/${editing.id}`,form);else await api.post("/admin/departments",form);setModal(false);await load();}catch(e){setError(errorMessage(e));}finally{setBusy(false);}};
  const remove=async item=>{if(!confirm(`Delete department "${item.name}"?`))return;try{await api.delete(`/admin/departments/${item.id}`);await load();}catch(e){setError(errorMessage(e));}};
  return <><PageHeading eyebrow="ADMINISTRATION" title="Departments" subtitle="Maintain the departments used for user assignment and review routing." action={<Button onClick={()=>open(null)}><Plus size={17}/> Add department</Button>}/>{error&&<div className="alert alert-error">{error}</div>}{loading?<Spinner/>:items.length?<div className="department-grid">{items.map(d=><div className="department-card" key={d.id}><div className="dept-icon"><Building2/></div><div className="dept-card-content"><b>{d.name}</b><p>{d.description||"No description added."}</p></div><div className="dept-actions"><button className="icon-btn" onClick={()=>open(d)} title="Edit"><Settings size={16}/></button><button className="icon-btn danger-icon" onClick={()=>remove(d)} title="Delete"><Trash2 size={16}/></button></div></div>)}</div>:<Empty/>}
    {modal&&<Modal title={editing?"Edit department":"Create department"} onClose={()=>setModal(false)}><form className="form-stack" onSubmit={save}><Field label="Department name"><input required minLength="2" value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/></Field><Field label="Description"><textarea rows="3" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></Field><div className="modal-actions"><Button variant="secondary" type="button" onClick={()=>setModal(false)}>Cancel</Button><Button disabled={busy}>{busy?"Saving...":"Save department"}</Button></div></form></Modal>}
  </>;
}

export default function App() {
  const {user,loading}=useAuth();
  if(loading)return <Spinner/>;
  return <Routes>
    <Route path="/login" element={user?<Navigate to="/" replace/>:<Login/>}/>
    <Route path="/" element={<Protected><Shell><Dashboard/></Shell></Protected>}/>
    <Route path="/documents" element={<Protected><Shell><Documents/></Shell></Protected>}/>
    <Route path="/documents/:id" element={<Protected><Shell><DocumentDetail/></Shell></Protected>}/>
    <Route path="/approvals" element={<Protected roles={["HOD","QA"]}><Shell><Approvals/></Shell></Protected>}/>
    <Route path="/users" element={<Protected roles={["Admin"]}><Shell><UsersPage/></Shell></Protected>}/>
    <Route path="/departments" element={<Protected roles={["Admin"]}><Shell><Departments/></Shell></Protected>}/>
    <Route path="*" element={<Navigate to={user?"/":"/login"} replace/>}/>
  </Routes>;
}
