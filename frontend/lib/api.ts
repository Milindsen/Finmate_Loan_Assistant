export type Profile = {id:string; name:string; occupation:string; monthly_income:number; limit:number; credit_score:number};
export type Application = {id:string;profile_id:string;stage:"started"|"terms"|"verification"|"decision";amount:number|null;tenure:number|null;emi:number|null;status:string;reason:string|null};
export const currency = (n:number) => new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:0}).format(n);
export const applicationKey = "finmate.demo.application.v2";
export function storedId() { try { return sessionStorage.getItem(applicationKey); } catch { return null; } }
export function rememberId(id:string|null) { try { if(id) sessionStorage.setItem(applicationKey,id); else sessionStorage.removeItem(applicationKey); } catch {} }
export async function api<T>(path:string, body?:unknown, headers?:Record<string,string>):Promise<T>{
 const response = await fetch("/api/"+path,{method:body===undefined?"GET":"POST",headers:{"Content-Type":"application/json",...headers},body:body===undefined?undefined:JSON.stringify(body),cache:"no-store"});
 const result=await response.json().catch(()=>({error:"The loan service is unavailable. Please try again."}));
 if(!response.ok || result.error)throw new Error(result.error||"The request could not be completed.");
 return result;
}
export const messageOf=(e:unknown)=>e instanceof Error?e.message:"The service could not be reached.";

