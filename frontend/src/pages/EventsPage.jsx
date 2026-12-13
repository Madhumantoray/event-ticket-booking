import {useEffect,useState} from "react";
import {api} from "../api";
import EventCard from "../components/EventCard";
const empty={name:"",venue:"",category:"",date_from:"",date_to:"",min_price:"",max_price:""};
export default function EventsPage(){
 const [events,setEvents]=useState([]);const [filters,setFilters]=useState(empty);const [loading,setLoading]=useState(true);const [error,setError]=useState("");const [notice,setNotice]=useState("");
 async function load(values=filters){setLoading(true);setError("");try{const params=new URLSearchParams(Object.entries(values).filter(([,v])=>v!==""));setEvents(await api(`/events/search?${params.toString()}`));}catch(e){setError(e.message);}finally{setLoading(false);}}
 useEffect(()=>{load(empty);},[]);
 async function search(e){e.preventDefault();await load(filters);}
 const set=(key,value)=>setFilters(old=>({...old,[key]:value}));
 async function book(event,tickets){setNotice("");setError("");try{const booking=await api(`/bookings/${event.id}/book`,{method:"POST",body:JSON.stringify({tickets})});setNotice(`Booking #${booking.id} confirmed.`);await load();}catch(e){setError(e.message);}}
 return <div><section className="overflow-hidden rounded-[2rem] bg-gradient-to-r from-violet-900 via-indigo-800 to-slate-900 px-6 py-10 text-white sm:px-10 sm:py-14"><p className="text-xs font-bold uppercase tracking-[.3em] text-violet-200">Discover something extraordinary</p><h1 className="mt-4 max-w-2xl text-4xl font-black leading-tight sm:text-6xl">The best nights become <span className="text-violet-300">your stories.</span></h1><p className="mt-4 max-w-xl text-violet-100">Find concerts, conferences, theatre and sports events happening around you.</p></section>
 <section className="mt-9"><div className="mb-5 flex flex-wrap items-end justify-between gap-3"><div><p className="text-sm font-bold uppercase tracking-widest text-violet-700">The calendar</p><h2 className="mt-1 text-2xl font-black">Explore events</h2></div><p className="text-sm text-slate-500">{events.length} upcoming events</p></div>
 <form onSubmit={search} className="mb-7 grid gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-4">
 <input aria-label="Search event name" placeholder="Event name" value={filters.name} onChange={e=>set("name",e.target.value)} className="rounded-xl border border-slate-200 px-3 py-3 text-sm"/>
 <input aria-label="Search venue" placeholder="Venue" value={filters.venue} onChange={e=>set("venue",e.target.value)} className="rounded-xl border border-slate-200 px-3 py-3 text-sm"/>
 <select aria-label="Category" value={filters.category} onChange={e=>set("category",e.target.value)} className="rounded-xl border border-slate-200 px-3 py-3 text-sm"><option value="">All categories</option><option value="concert">Concert</option><option value="conference">Conference</option><option value="sports">Sports</option><option value="theatre">Theatre</option></select>
 <input aria-label="Minimum price" type="number" min="0" placeholder="Min ₹" value={filters.min_price} onChange={e=>set("min_price",e.target.value)} className="rounded-xl border border-slate-200 px-3 py-3 text-sm"/>
 <input aria-label="Maximum price" type="number" min="0" placeholder="Max ₹" value={filters.max_price} onChange={e=>set("max_price",e.target.value)} className="rounded-xl border border-slate-200 px-3 py-3 text-sm"/>
 <label className="text-xs font-semibold text-slate-500">From<input aria-label="Date from" type="date" value={filters.date_from} onChange={e=>set("date_from",e.target.value)} className="mt-1 block w-full rounded-xl border border-slate-200 px-3 py-3 text-sm text-slate-900"/></label>
 <label className="text-xs font-semibold text-slate-500">To<input aria-label="Date to" type="date" value={filters.date_to} onChange={e=>set("date_to",e.target.value)} className="mt-1 block w-full rounded-xl border border-slate-200 px-3 py-3 text-sm text-slate-900"/></label>
 <div className="flex gap-2"><button className="flex-1 rounded-xl bg-violet-700 px-4 py-3 text-sm font-bold text-white">Apply filters</button><button type="button" onClick={()=>{setFilters(empty);load(empty);}} className="rounded-xl border border-slate-200 px-4 py-3 text-sm font-semibold">Clear</button></div></form>
 {notice&&<p role="status" className="mb-5 rounded-xl bg-emerald-50 p-4 text-sm font-semibold text-emerald-800">{notice}</p>}{error&&<p role="alert" className="mb-5 rounded-xl bg-rose-50 p-4 text-sm text-rose-700">{error}</p>}
 {loading?<p className="py-12 text-center text-slate-500">Finding events…</p>:events.length?<div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">{events.map(event=><EventCard key={event.id} event={event} onBook={book}/>)}</div>:<div className="rounded-3xl border border-dashed border-slate-300 bg-white py-16 text-center"><p className="text-lg font-bold">No events found</p><p className="mt-2 text-sm text-slate-500">Try adjusting your search filters.</p></div>}
 </section></div>;
}
