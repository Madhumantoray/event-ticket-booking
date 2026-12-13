const API_BASE = import.meta.env.VITE_API_URL || "/api";
export function getToken(){return localStorage.getItem("evently_token");}
export async function api(path,options={}){
 const token=getToken();
 const headers={...(options.body?{"Content-Type":"application/json"}:{}),...options.headers};
 if(token)headers.Authorization=`Bearer ${token}`;
 const response=await fetch(`${API_BASE}${path}`,{...options,headers});
 if(response.status===204)return null;
 const data=await response.json().catch(()=>({}));
 if(!response.ok){const error=new Error(data.detail||"Something went wrong. Please try again.");error.status=response.status;throw error;}
 return data;
}
