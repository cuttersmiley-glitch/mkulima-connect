import { createContext, useContext, useEffect, useState } from "react";
import { Routes, Route, Link, useNavigate, useParams, Navigate } from "react-router-dom";
import { api } from "./api";

const Ctx = createContext();
const useApp = () => useContext(Ctx);

function Alert({ msg, type = "danger" }) {
  return msg ? <div className={`alert alert-${type}`}>{msg}</div> : null;
}

function Navbar() {
  const { user, logout, cart } = useApp();
  return (
    <nav className="navbar navbar-expand navbar-dark bg-success mb-4">
      <div className="container">
        <Link className="navbar-brand fw-bold" to="/">🌽 MkulimaConnect</Link>
        <div className="navbar-nav ms-auto align-items-center flex-wrap">
          <Link className="nav-link" to="/">Market</Link>
          {user?.role === "buyer" && <Link className="nav-link" to="/cart">Cart ({cart.length})</Link>}
          {user?.role === "buyer" && <Link className="nav-link" to="/orders">My Orders</Link>}
          {user?.role === "farmer" && <Link className="nav-link" to="/dashboard">Dashboard</Link>}
          {user && <Link className="nav-link d-flex align-items-center gap-1" to="/profile">
          {user.avatar ? <img src={user.avatar} alt="" width="26" height="26" className="rounded-circle" style={{ objectFit: "cover" }} /> : "👤"} Profile</Link>}
          {user ? <button className="btn btn-sm btn-light ms-2" onClick={logout}>Logout ({user.username})</button>
                : <><Link className="nav-link" to="/login">Login</Link><Link className="nav-link" to="/register">Register</Link></>}
        </div>
      </div>
    </nav>
  );
}

function Market() {
  const { addToCart, user } = useApp();
  const [products, setProducts] = useState([]);
  const [q, setQ] = useState(""); const [category, setCategory] = useState(""); const [location, setLocation] = useState("");
  const [page, setPage] = useState(1); const [next, setNext] = useState(null); const [err, setErr] = useState("");
  const [added, setAdded] = useState(null);
  useEffect(() => {
    const p = new URLSearchParams({ page, search: q, category, location });
    api(`/products/?${p}`).then(d => { setProducts(d.results); setNext(d.next); }).catch(e => setErr(e.message));
  }, [q, category, location, page]);
  return (
    <div className="container">
      <div className="row g-2 mb-3">
        <div className="col-md-5"><input className="form-control" placeholder="Search produce…" value={q} onChange={e => { setQ(e.target.value); setPage(1); }} /></div>
        <div className="col-6 col-md-3">
          <select className="form-select" value={category} onChange={e => { setCategory(e.target.value); setPage(1); }}>
            <option value="">All categories</option>
            {["fruits", "vegetables", "grains", "tubers", "tea", "other"].map(c => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div className="col-6 col-md-4"><input className="form-control" placeholder="Location (e.g. Kisii)" value={location} onChange={e => { setLocation(e.target.value); setPage(1); }} /></div>
      </div>
      <Alert msg={err} />
      <div className="row g-3">
        {products.map(p => (
          <div className="col-6 col-md-4 col-lg-3" key={p.id}>
            <div className="card h-100 shadow-sm">
              {p.image ? <img src={p.image} className="card-img-top" style={{ height: 150, objectFit: "cover" }} alt={p.name} />
                       : <div className="bg-secondary-subtle d-flex align-items-center justify-content-center" style={{ height: 150, fontSize: 48 }}>🥬</div>}
              <div className="card-body">
                <h6 className="card-title mb-1">{p.name}</h6>
                <div className="text-success fw-bold">KES {p.price}/{p.unit}</div>
                <small className="text-muted d-block">{p.quantity} {p.unit} left · {p.location || "—"}</small>
                <small className="text-muted">by {p.farmer_name}</small>
              </div>
              <div className="card-footer bg-white border-0">
                {user?.role === "buyer" ? (
                  <button className="btn btn-sm btn-success w-100"
                    onClick={() => { addToCart(p); setAdded(p.id); setTimeout(() => setAdded(null), 1500); }}>
                    {added === p.id ? "Added ✓" : "Add to cart"}
                  </button>
                ) : !user ? (
                  <Link className="btn btn-sm btn-outline-success w-100" to="/login">Login to buy</Link>
                ) : null}
              </div>
            </div>
          </div>
        ))}
      </div>
      {!products.length && !err && <p className="text-muted">No produce found.</p>}
      <div className="d-flex justify-content-between mt-3">
        <button className="btn btn-outline-secondary btn-sm" disabled={page === 1} onClick={() => setPage(page - 1)}>← Prev</button>
        <button className="btn btn-outline-secondary btn-sm" disabled={!next} onClick={() => setPage(page + 1)}>Next →</button>
      </div>
    </div>
  );
}

function Home() {
  const { user } = useApp();
  const steps = [
    ["👩🏾‍🌾", "Farmers list produce", "Add what you harvested, with price, quantity and photos."],
    ["🛒", "Buyers order directly", "Search by crop and location and skip the middleman."],
    ["📲", "Pay with M-Pesa", "Secure STK Push payment, and the farmer sees the sale instantly."],
  ];
  return (
    <>
      <div className="bg-success text-white text-center py-5 mb-5" style={{ marginTop: -24 }}>
        <div className="container py-4">
          <h1 className="display-5 fw-bold">Fresh from the farm, fair for everyone</h1>
          <p className="lead mb-4">Buy produce straight from farmers. No middlemen. Pay with M-Pesa.</p>
          <Link className="btn btn-light btn-lg me-2" to="/market">Browse produce</Link>
          {!user && <Link className="btn btn-outline-light btn-lg" to="/register">Join as a farmer</Link>}
        </div>
      </div>
      <div className="container mb-5">
        <h3 className="text-center mb-4">How it works</h3>
        <div className="row g-3 text-center">
          {steps.map(([icon, title, text]) => (
            <div className="col-md-4" key={title}>
              <div className="card h-100 shadow-sm"><div className="card-body">
                <div style={{ fontSize: 44 }}>{icon}</div><h5>{title}</h5><p className="text-muted mb-0">{text}</p>
              </div></div>
            </div>
          ))}
        </div>
      </div>
    </>
  );
}

function PasswordInput({ value, onChange, placeholder, className = "mb-2", ...rest }) {
  const [show, setShow] = useState(false);
  return (
    <div className={`input-group ${className}`}>
      <input className="form-control" type={show ? "text" : "password"} placeholder={placeholder}
        value={value} onChange={onChange} {...rest} />
      <button type="button" className="btn btn-outline-secondary" onClick={() => setShow(!show)}
        aria-label={show ? "Hide password" : "Show password"}>{show ? "🙈" : "👁️"}</button>
    </div>
  );
}
function Login() {
  const { login } = useApp(); const nav = useNavigate();
  const [f, setF] = useState({ username: "", password: "" }); const [err, setErr] = useState("");
  const submit = async e => { e.preventDefault(); try { await login(f.username, f.password); nav("/"); } catch (x) { setErr(x.message); } };
  return (
    <div className="container" style={{ maxWidth: 420 }}>
      <h3>Login</h3><Alert msg={err} />
      <form onSubmit={submit}>
        <input className="form-control mb-2" placeholder="Username" value={f.username} onChange={e => setF({ ...f, username: e.target.value })} required />
        <PasswordInput className="mb-3" placeholder="Password" value={f.password} onChange={e => setF({ ...f, password: e.target.value })} required />
        <button className="btn btn-success w-100">Login</button>
      </form>      <div className="mt-3 text-center"><Link to="/forgot">Forgot password?</Link></div>
    </div>
  );
}

function Register() {
  const nav = useNavigate();
  const [f, setF] = useState({ username: "", email: "", password: "", role: "buyer", phone: "", location: "" }); const [err, setErr] = useState("");
  const set = k => e => setF({ ...f, [k]: e.target.value });
  const submit = async e => { e.preventDefault(); try { await api("/register/", { method: "POST", body: f }); nav("/login"); } catch (x) { setErr(x.message); } };
  return (
    <div className="container" style={{ maxWidth: 420 }}>
      <h3>Create account</h3><Alert msg={err} />
      <form onSubmit={submit}>
        <select className="form-select mb-2" value={f.role} onChange={set("role")}><option value="buyer">I want to buy produce</option><option value="farmer">I am a farmer</option></select>
        <input className="form-control mb-2" placeholder="Username" value={f.username} onChange={set("username")} required />
        <input className="form-control mb-2" type="email" placeholder="Email (for password reset)" value={f.email} onChange={set("email")} required />
        <PasswordInput placeholder="Password (min 6)" value={f.password} onChange={set("password")} required />
        <input className="form-control mb-2" placeholder="Phone (07XXXXXXXX)" value={f.phone} onChange={set("phone")} required />
        <input className="form-control mb-3" placeholder="Location (e.g. Kisii)" value={f.location} onChange={set("location")} />
        <button className="btn btn-success w-100">Register</button>
      </form>
    </div>
  );
}

function Cart() {
  const { cart, setCart, user } = useApp(); const nav = useNavigate();
  const [phone, setPhone] = useState(user?.phone || ""); const [msg, setMsg] = useState(""); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const [method, setMethod] = useState("pickup"); const [address, setAddress] = useState("");
  const DELIVERY_FEE = 150;
  const subtotal = cart.reduce((s, i) => s + i.price * i.qty, 0);
  const fee = method === "delivery" ? DELIVERY_FEE : 0;
  const total = subtotal + fee;
  const upd = (id, qty) => setCart(cart.map(i => i.id === id ? { ...i, qty: Math.max(1, Math.min(i.quantity, +qty || 1)) } : i));
  const checkout = async () => {
    setErr(""); setBusy(true);
    try {
      const order = await api("/orders/", { method: "POST", body: { phone, delivery_method: method, delivery_address: address, items: cart.map(i => ({ product: i.id, quantity: i.qty })) } });
      const r = await api(`/orders/${order.id}/pay/`, { method: "POST" });
      setMsg(r.detail);
        for (let n = 0; n < 20; n++) {
        await new Promise(r => setTimeout(r, 5000));
        let v = {};
        try { v = await api(`/orders/${order.id}/verify/`, { method: "POST" }); } catch {}
        if (v.status === "paid") { setCart([]); nav("/orders"); return; }
        if (v.status === "failed") throw new Error(v.detail ? `Payment failed: ${v.detail}` : "Payment failed or was cancelled.");
      }
      throw new Error("Payment not confirmed yet. Check My Orders shortly.");
    } catch (x) { setErr(x.message); } finally { setBusy(false); }
  };
  if (!cart.length) return <div className="container"><p>Your cart is empty. <Link to="/market">Browse the market</Link></p></div>;
  return (
    <div className="container">
      <h3>Your cart</h3><Alert msg={err} /><Alert msg={msg} type="info" />
      <ul className="list-group mb-3">
        {cart.map(i => (
          <li key={i.id} className="list-group-item d-flex justify-content-between align-items-center flex-wrap gap-2">
            <span>{i.name} <small className="text-muted">KES {i.price}/{i.unit}</small></span>
            <span className="d-flex gap-2 align-items-center">
              <input type="number" className="form-control form-control-sm" style={{ width: 80 }} value={i.qty} onChange={e => upd(i.id, e.target.value)} />
              <button className="btn btn-sm btn-outline-danger" onClick={() => setCart(cart.filter(c => c.id !== i.id))}>✕</button>
            </span>
          </li>
        ))}
      </ul>
      <div className="card mb-3"><div className="card-body">
        <h6>How do you want to receive it?</h6>
        <div className="form-check">
          <input className="form-check-input" type="radio" id="pickup" checked={method === "pickup"} onChange={() => setMethod("pickup")} />
          <label className="form-check-label" htmlFor="pickup">🏪 Pickup from the farm (free)</label>
        </div>
        <div className="form-check mb-2">
          <input className="form-check-input" type="radio" id="delivery" checked={method === "delivery"} onChange={() => setMethod("delivery")} />
          <label className="form-check-label" htmlFor="delivery">🚚 Delivery (+KES {DELIVERY_FEE})</label>
        </div>
        {method === "delivery" && <input className="form-control" placeholder="Delivery address (town, estate, landmark)" value={address} onChange={e => setAddress(e.target.value)} />}
      </div></div>
      <div className="text-muted">Subtotal: KES {subtotal.toFixed(2)}</div>
      {fee > 0 && <div className="text-muted">Delivery: KES {fee.toFixed(2)}</div>}
      <h5>Total: KES {total.toFixed(2)}</h5>
      <input className="form-control my-2" style={{ maxWidth: 300 }} placeholder="M-Pesa phone (07XXXXXXXX)" value={phone} onChange={e => setPhone(e.target.value)} />
      <button className="btn btn-success" disabled={busy || !phone || (method === "delivery" && !address.trim())} onClick={checkout}>{busy ? "Waiting for payment…" : "Pay with M-Pesa"}</button>
    </div>
  );
}
function Orders() {
  const [orders, setOrders] = useState([]);
  useEffect(() => {
    (async () => {
      let list = await api("/orders/");
      const pending = list.filter(o => o.status === "pending");
      if (pending.length) {
        await Promise.all(pending.map(o => api(`/orders/${o.id}/verify/`, { method: "POST" }).catch(() => {})));
        list = await api("/orders/");
      }
      setOrders(list);
    })();
  }, []);
  return (
    <div className="container"><h3>My orders</h3>
      {orders.map(o => (
        <div className="card mb-2" key={o.id}><div className="card-body">
          <div className="d-flex justify-content-between"><strong>Order #{o.id}</strong>
            <span className={`badge bg-${o.status === "paid" ? "success" : o.status === "failed" ? "danger" : "warning"}`}>{o.status}</span></div>
          {o.items.map((i, k) => <div key={k} className="small">{i.product_name} × {i.quantity} @ KES {i.price}</div>)}          <div className="small text-muted">{o.delivery_method === "delivery" ? `🚚 Delivery to ${o.delivery_address} (+KES ${o.delivery_fee})` : "🏪 Pickup from the farm"}</div>
          <div className="fw-bold mt-1">KES {o.total}</div>
        </div></div>
      ))}
      {!orders.length && <p className="text-muted">No orders yet.</p>}
    </div>
  );
}

function Dashboard() {
  const [mine, setMine] = useState([]); const [sales, setSales] = useState({ earnings: 0, rows: [] }); const [err, setErr] = useState("");
  const blank = { name: "", category: "vegetables", price: "", unit: "kg", quantity: "", location: "", description: "" };
  const [f, setF] = useState(blank); const [img, setImg] = useState(null); const [editId, setEditId] = useState(null);
  const load = () => {
    api("/products/?mine=1").then(d => setMine(d.results)).catch(e => setErr(e.message));
    api("/farmer/orders/").then(setSales).catch(() => {});
  };
  useEffect(load, []);
  const set = k => e => setF({ ...f, [k]: e.target.value });
  const save = async e => {
    e.preventDefault(); setErr("");
    const form = new FormData(); Object.entries(f).forEach(([k, v]) => form.append(k, v)); if (img) form.append("image", img);
    try { await api(editId ? `/products/${editId}/` : "/products/", { method: editId ? "PATCH" : "POST", form }); setF(blank); setImg(null); setEditId(null); load(); }
    catch (x) { setErr(x.message); }
  };
  const del = async id => { if (confirm("Delete this listing?")) { try { await api(`/products/${id}/`, { method: "DELETE" }); } catch {} load(); } };
  return (
    <div className="container">
      <div className="row g-3 mb-3">
        <div className="col-md-4"><div className="card text-bg-success"><div className="card-body"><div>Total earnings</div><h3>KES {sales.earnings}</h3></div></div></div>
        <div className="col-md-4"><div className="card"><div className="card-body"><div>Active listings</div><h3>{mine.length}</h3></div></div></div>
        <div className="col-md-4"><div className="card"><div className="card-body"><div>Items sold</div><h3>{sales.rows.length}</h3></div></div></div>
      </div>
      <h5>{editId ? "Edit listing" : "Add produce"}</h5><Alert msg={err} />
      <form onSubmit={save} className="row g-2 mb-4">
        <div className="col-md-4"><input className="form-control" placeholder="Name (e.g. Bananas)" value={f.name} onChange={set("name")} required /></div>
        <div className="col-6 col-md-2"><select className="form-select" value={f.category} onChange={set("category")}>{["fruits", "vegetables", "grains", "tubers", "tea", "other"].map(c => <option key={c}>{c}</option>)}</select></div>
        <div className="col-6 col-md-2"><input className="form-control" type="number" placeholder="Price KES" value={f.price} onChange={set("price")} required /></div>
        <div className="col-4 col-md-1"><input className="form-control" placeholder="Unit" value={f.unit} onChange={set("unit")} /></div>
        <div className="col-4 col-md-1"><input className="form-control" type="number" placeholder="Qty" value={f.quantity} onChange={set("quantity")} required /></div>
        <div className="col-4 col-md-2"><input className="form-control" placeholder="Location" value={f.location} onChange={set("location")} /></div>
        <div className="col-md-6"><input className="form-control" placeholder="Description" value={f.description} onChange={set("description")} /></div>
        <div className="col-md-4"><input className="form-control" type="file" accept="image/*" onChange={e => setImg(e.target.files[0])} /></div>
        <div className="col-md-2"><button className="btn btn-success w-100">{editId ? "Update" : "Add"}</button></div>
      </form>
      <h5>My listings</h5>
      <div className="table-responsive mb-4"><table className="table table-sm bg-white">
        <thead><tr><th>Name</th><th>Price</th><th>Stock</th><th></th></tr></thead>
        <tbody>{mine.map(p => (
          <tr key={p.id}><td>{p.name}</td><td>KES {p.price}/{p.unit}</td><td>{p.quantity}</td>
            <td className="text-end"><button className="btn btn-sm btn-outline-primary me-1" onClick={() => { setEditId(p.id); setF({ name: p.name, category: p.category, price: p.price, unit: p.unit, quantity: p.quantity, location: p.location, description: p.description }); window.scrollTo(0, 0); }}>Edit</button>
              <button className="btn btn-sm btn-outline-danger" onClick={() => del(p.id)}>Delete</button></td></tr>))}</tbody>
      </table></div>
      <h5>Paid orders</h5>
      <div className="table-responsive"><table className="table table-sm bg-white">
        <thead><tr><th>Order</th><th>Buyer</th><th>Phone</th><th>Product</th><th>Qty</th><th>Amount</th><th>Delivery</th></tr></thead>
        <tbody>{sales.rows.map((r, i) => <tr key={i}><td>#{r.order}</td><td>{r.buyer}</td><td>{r.phone}</td><td>{r.product}</td><td>{r.quantity}</td><td>KES {r.amount}</td>
          <td>{r.delivery_method === "delivery" ? `🚚 ${r.delivery_address}` : "🏪 Pickup"}</td></tr>)}</tbody>
      </table></div>
    </div>
  );
}
function ForgotPassword() {
  const [email, setEmail] = useState(""); const [msg, setMsg] = useState(""); const [err, setErr] = useState("");
  const submit = async e => {
    e.preventDefault(); setErr(""); setMsg("");
    try { const r = await api("/password-reset/", { method: "POST", body: { email } }); setMsg(r.detail); } catch (x) { setErr(x.message); }
  };
  return (
    <div className="container" style={{ maxWidth: 420 }}>
      <h3>Forgot password</h3><Alert msg={err} /><Alert msg={msg} type="success" />
      <form onSubmit={submit}>
        <input className="form-control mb-3" type="email" placeholder="Your account email" value={email} onChange={e => setEmail(e.target.value)} required />
        <button className="btn btn-success w-100">Send reset link</button>
      </form>
    </div>
  );
}

function ResetPassword() {
  const { uid, token } = useParams(); const nav = useNavigate();
  const [pw, setPw] = useState(""); const [err, setErr] = useState(""); const [msg, setMsg] = useState("");
  const submit = async e => {
    e.preventDefault(); setErr("");
    try { const r = await api("/password-reset/confirm/", { method: "POST", body: { uid, token, new_password: pw } }); setMsg(r.detail); setTimeout(() => nav("/login"), 1500); }
    catch (x) { setErr(x.message); }
  };
  return (
    <div className="container" style={{ maxWidth: 420 }}>
      <h3>Set a new password</h3><Alert msg={err} /><Alert msg={msg} type="success" />
      <form onSubmit={submit}>
        <PasswordInput className="mb-3" placeholder="New password (min 6)" value={pw} onChange={e => setPw(e.target.value)} required />
        <button className="btn btn-success w-100">Save password</button>
      </form>
    </div>
  );
}

function Profile() {
  const { user, setUser } = useApp();
  const [f, setF] = useState({ email: user.email || "", phone: user.phone || "", location: user.location || "" });
  const [img, setImg] = useState(null); const [msg, setMsg] = useState(""); const [err, setErr] = useState("");
  const [pw, setPw] = useState({ old_password: "", new_password: "" }); const [pwMsg, setPwMsg] = useState(""); const [pwErr, setPwErr] = useState("");
  const set = k => e => setF({ ...f, [k]: e.target.value });
  const save = async e => {
    e.preventDefault(); setMsg(""); setErr("");
    const form = new FormData(); Object.entries(f).forEach(([k, v]) => form.append(k, v)); if (img) form.append("avatar", img);
    try { const u = await api("/me/", { method: "PATCH", form }); setUser(u); setF({ email: u.email, phone: u.phone, location: u.location }); setImg(null); setMsg("Profile updated."); }
    catch (x) { setErr(x.message); }
  };
  const changePw = async e => {
    e.preventDefault(); setPwMsg(""); setPwErr("");
    try { const r = await api("/me/password/", { method: "POST", body: pw }); setPwMsg(r.detail); setPw({ old_password: "", new_password: "" }); }
    catch (x) { setPwErr(x.message); }
  };
  return (
    <div className="container" style={{ maxWidth: 520 }}>
      <h3>My profile</h3>
      <div className="text-center mb-3">
        {user.avatar ? <img src={user.avatar} alt="" width="110" height="110" className="rounded-circle" style={{ objectFit: "cover" }} />
                     : <div style={{ fontSize: 80 }}>👤</div>}
        <div className="fw-bold">{user.username} <span className="badge bg-success">{user.role}</span></div>
      </div>
      <Alert msg={err} /><Alert msg={msg} type="success" />
      <form onSubmit={save} className="mb-4">
        <label className="form-label small mb-0">Email</label>
        <input className="form-control mb-2" type="email" value={f.email} onChange={set("email")} required />
        <label className="form-label small mb-0">Phone (one number per account)</label>
        <input className="form-control mb-2" value={f.phone} onChange={set("phone")} required />
        <label className="form-label small mb-0">Location</label>
        <input className="form-control mb-2" value={f.location} onChange={set("location")} />
        <label className="form-label small mb-0">Profile photo</label>
        <input className="form-control mb-3" type="file" accept="image/*" onChange={e => setImg(e.target.files[0])} />
        <button className="btn btn-success w-100">Save changes</button>
      </form>
      <h5>Change password</h5><Alert msg={pwErr} /><Alert msg={pwMsg} type="success" />
      <form onSubmit={changePw}>
        <PasswordInput placeholder="Current password" value={pw.old_password} onChange={e => setPw({ ...pw, old_password: e.target.value })} required />
        <PasswordInput placeholder="New password (min 6)" value={pw.new_password} onChange={e => setPw({ ...pw, new_password: e.target.value })} required />
        <button className="btn btn-outline-success w-100">Change password</button>
      </form>
    </div>
  );
}
export default function App() {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);
  const [cart, setCart] = useState(() => JSON.parse(localStorage.getItem("cart") || "[]"));
  useEffect(() => localStorage.setItem("cart", JSON.stringify(cart)), [cart]);
  useEffect(() => {
    if (!localStorage.getItem("token")) return setReady(true);
    api("/me/").then(setUser).catch(() => localStorage.removeItem("token")).finally(() => setReady(true));
  }, []);
  const login = async (username, password) => {
    const t = await api("/token/", { method: "POST", body: { username, password } });
    localStorage.setItem("token", t.access);
    setUser(await api("/me/"));
  };
  const logout = () => { localStorage.removeItem("token"); setUser(null); setCart([]); };
  const addToCart = p => setCart(c => c.find(i => i.id === p.id)
    ? c.map(i => i.id === p.id ? { ...i, qty: Math.min(p.quantity, i.qty + 1) } : i)
    : [...c, { ...p, qty: 1 }]);
  if (!ready) return null;
  const guard = (role, el) => (user?.role === role ? el : <Navigate to="/login" />);
  return (
    <Ctx.Provider value={{ user, setUser, login, logout, cart, setCart, addToCart }}>
      <Navbar />
      <Routes>
        
        <Route path="/" element={<Home />} />
        <Route path="/market" element={<Market />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/cart" element={guard("buyer", <Cart />)} />
        <Route path="/orders" element={guard("buyer", <Orders />)} />
        <Route path="/dashboard" element={guard("farmer", <Dashboard />)} />
        <Route path="/forgot" element={<ForgotPassword />} />
        <Route path="/reset/:uid/:token" element={<ResetPassword />} />
        <Route path="/profile" element={user ? <Profile /> : <Navigate to="/login" />} />
      </Routes>
      <footer className="text-center text-muted py-4 mt-5 border-top small">
  © 2026 MkulimaConnect · Connecting farmers to buyers
</footer>
    </Ctx.Provider>
  );
}