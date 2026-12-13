import {useState} from "react";
const dateLabel=value=>new Date(value).toLocaleString(undefined,{dateStyle:"medium",timeStyle:"short"});
export default function EventCard({event,onBook}){
 const [tickets,setTickets]=useState(1);const started=new Date(event.starts_at)<=new Date();
 return <article className="group flex flex-col overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm transition hover:-translate-y-1 hover:shadow-xl">
  <div className="relative flex min-h-36 items-end bg-gradient-to-br from-violet-800 via-indigo-700 to-slate-900 p-6 text-white"><span className="absolute right-5 top-5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold uppercase tracking-wider">{event.category}</span><div><p className="text-xs font-semibold uppercase tracking-[.2em] text-violet-200">{event.code}</p><h2 className="mt-2 text-2xl font-bold">{event.name}</h2></div></div>
  <div className="flex flex-1 flex-col p-5"><p className="text-sm text-slate-600">📍 {event.venue}</p><p className="mt-2 text-sm text-slate-600">◷ {dateLabel(event.starts_at)}</p>
   <div className="mt-5 flex items-center justify-between"><div><p className="text-2xl font-black">₹{Number(event.ticket_price).toLocaleString("en-IN")}</p><p className="text-xs text-slate-500">{event.seats_available} seats left</p></div><input aria-label={`Tickets for ${event.name}`} type="number" min="1" max={event.seats_available} value={tickets} onChange={e=>setTickets(Math.max(1,Math.min(event.seats_available||1,Number(e.target.value))))} className="w-16 rounded-xl border border-slate-200 px-2 py-2 text-center" disabled={!event.seats_available||started}/></div>
   <button onClick={()=>onBook(event,tickets)} disabled={!event.seats_available||started} className="mt-5 w-full rounded-xl bg-violet-700 px-4 py-3 font-semibold text-white hover:bg-violet-800 disabled:cursor-not-allowed disabled:bg-slate-300">{started?"Event started":event.seats_available?"Book tickets":"Sold out"}</button>
  </div>
 </article>;
}
