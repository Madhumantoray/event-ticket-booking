import {NavLink,Outlet} from "react-router-dom";
import {useAuth} from "../auth/AuthContext";
export default function Layout(){
 const {user,logout}=useAuth();
 const link=({isActive})=>`rounded-full px-3 py-2 text-sm font-medium transition ${isActive?"bg-violet-100 text-violet-800":"text-slate-600 hover:bg-slate-100"}`;
 return <div className="min-h-screen bg-[#f7f7fb] text-slate-900">
  <header className="sticky top-0 z-20 border-b border-slate-200/80 bg-white/90 backdrop-blur"><div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
   <NavLink to="/events" className="flex items-center gap-2 text-xl font-black tracking-tight"><span className="grid h-9 w-9 place-items-center rounded-xl bg-violet-700 text-white">e</span>evently</NavLink>
   {user&&<nav className="flex flex-wrap items-center gap-1"><NavLink to="/events" className={link}>Discover</NavLink><NavLink to="/bookings" className={link}>My tickets</NavLink>{user.role==="admin"&&<NavLink to="/admin/events" className={link}>Manage events</NavLink>}</nav>}
   <div className="flex items-center gap-3">{user?<><span className="hidden text-sm text-slate-500 sm:block">{user.email}</span><button onClick={logout} className="rounded-full border border-slate-200 px-4 py-2 text-sm font-semibold hover:bg-slate-50">Log out</button></>:<><NavLink to="/login" className="text-sm font-semibold">Log in</NavLink><NavLink to="/register" className="rounded-full bg-violet-700 px-4 py-2 text-sm font-semibold text-white">Create account</NavLink></>}</div>
  </div></header>
  <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 sm:py-12"><Outlet/></main>
  <footer className="border-t border-slate-200 bg-white px-4 py-6 text-center text-xs text-slate-500">Made for the moments that matter · Evently</footer>
 </div>;
}
