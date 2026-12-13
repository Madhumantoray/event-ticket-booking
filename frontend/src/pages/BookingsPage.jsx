import {useEffect,useState} from "react";
import {api} from "../api";
export default function BookingsPage(){
 const [items,setItems]=useState([]);const [error,setError]=useState("");const [loading,setLoading]=useState(true);
 async function load(){try{setItems(await api("/bookings/me"));}catch(e){setError(e.message);}finally{setLoading(false);}}
 useEffect(()=>{load();},[]);
 async function cancel(id){try{await api(`/bookings/${id}/cancel`,{method:"POST"});await load();}catch(e){setError(e.message);}}
 return <section><p className="text-sm font-bold uppercase tracking-widest text-violet-700">Your plans</p><h1 className="mt-1 text-3xl font-black">My tickets</h1><p className="mt-2 text-slate-500">All your bookings, in one place.</p>{error&&<p role="alert" className="mt-5 text-rose-600">{error}</p>}
 {loading?<p className="py-12 text-slate-500">Loading bookings…</p>:items.length?<div className="mt-7 grid gap-4">{items.map(b=><article key={b.id} className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div><p className="font-bold">Booking #{b.id} · Event #{b.event_id}</p><p className="mt-1 text-sm text-slate-500">{b.tickets} ticket(s) · ₹{Number(b.total_price).toLocaleString("en-IN")}</p><p className="mt-1 text-xs text-slate-500">Booked {new Date(b.booked_at).toLocaleString()}</p></div><div className="flex items-center gap-3"><span className={`rounded-full px-3 py-1 text-xs font-bold ${b.status==="confirmed"?"bg-emerald-100 text-emerald-800":"bg-slate-100 text-slate-500"}`}>{b.status}</span>{b.status==="confirmed"&&new Date(b.event_starts_at)>new Date()&&<button onClick={()=>cancel(b.id)} className="rounded-xl border border-rose-200 px-3 py-2 text-sm font-semibold text-rose-700">Cancel</button>}</div></article>)}</div>:<div className="mt-8 rounded-3xl bg-white p-12 text-center text-slate-500">No bookings yet. Find an event to get started.</div>}</section>;
}
