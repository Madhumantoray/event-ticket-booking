import {BrowserRouter,Navigate,Route,Routes} from "react-router-dom";
import {AuthProvider} from "./auth/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Layout from "./components/Layout";
import {LoginPage,RegisterPage} from "./pages/AuthPages";
import EventsPage from "./pages/EventsPage";
import BookingsPage from "./pages/BookingsPage";
import AdminEventsPage from "./pages/AdminEventsPage";
function AppRoutes(){return <Routes><Route element={<Layout/>}><Route path="/" element={<Navigate to="/events" replace/>}/><Route path="/login" element={<LoginPage/>}/><Route path="/register" element={<RegisterPage/>}/><Route element={<ProtectedRoute/>}><Route path="/events" element={<EventsPage/>}/><Route path="/bookings" element={<BookingsPage/>}/></Route><Route element={<ProtectedRoute admin/>}><Route path="/admin/events" element={<AdminEventsPage/>}/></Route><Route path="*" element={<Navigate to="/events" replace/>}/></Route></Routes>;}
export default function App(){return <BrowserRouter><AuthProvider><AppRoutes/></AuthProvider></BrowserRouter>;}
