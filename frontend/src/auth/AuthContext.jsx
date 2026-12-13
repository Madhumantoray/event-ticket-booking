import {createContext,useContext,useMemo,useState} from "react";
import {api} from "../api";
const AuthContext=createContext(null);
export function AuthProvider({children}){
 const [user,setUser]=useState(()=>{try{return JSON.parse(localStorage.getItem("evently_user")||"null");}catch{return null;}});
 async function login(email,password){
  const result=await api("/auth/login",{method:"POST",body:JSON.stringify({email,password})});
  localStorage.setItem("evently_token",result.access_token);localStorage.setItem("evently_user",JSON.stringify(result.user));setUser(result.user);return result.user;
 }
 async function register(email,password){return api("/auth/register",{method:"POST",body:JSON.stringify({email,password})});}
 function logout(){localStorage.removeItem("evently_token");localStorage.removeItem("evently_user");setUser(null);}
 const value=useMemo(()=>({user,login,register,logout}),[user]);
 return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
export function useAuth(){const context=useContext(AuthContext);if(!context)throw new Error("useAuth must be used inside AuthProvider");return context;}
