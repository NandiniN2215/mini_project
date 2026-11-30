import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { Activity, Sprout, CloudSun, FlaskConical, Leaf, ShoppingBasket, Mic, MicOff, Camera, Upload, RefreshCw, Save, Languages, Menu, X, Wind, Droplets, Thermometer, AlertTriangle, CheckCircle2, Volume2, Search, Building2, MapPin, Pencil, Trash2, Plus } from "lucide-react";
import "./styles.css";

const API=(import.meta.env.VITE_API_BASE_URL||"http://127.0.0.1:5000").replace(/\/+$/,"");
const translations = {
 en:{dashboard:"Dashboard",advisor:"Crop Advisor",disease:"Disease Check",market:"Mandi Prices",library:"Crop Library",reports:"Saved Reports",farms:"Farm Management",welcome:"Grow smarter with CropWise",subtitle:"Practical farm insights for better decisions.",weather:"Local weather",recommend:"Crop recommendations",soil:"Soil & field inputs",analyze:"Find suitable crops",save:"Save report",refresh:"Refresh",language:"ಕನ್ನಡ",assistant:"Voice assistant",assistantHint:"Ask about weather, crops, soil, or market prices.",listening:"Listening…",speak:"Speak",stop:"Stop",temperature:"Temperature",humidity:"Humidity",rain:"Rainfall",wind:"Wind",ph:"Soil pH",nitrogen:"Nitrogen (N)",phosphorus:"Phosphorus (P)",potassium:"Potassium (K)",rainfall:"Expected rainfall (mm)",empty:"Enter your field values and run the advisor.",diseaseTitle:"Check a leaf photo",diseaseHint:"Use your camera or upload a clear leaf photo. Diagnosis needs a configured AI model.",choose:"Choose photo",analyzeImage:"Analyze image",marketTitle:"Official mandi prices",marketHint:"Search official data.gov.in records. Configure a valid API key and resource ID on the backend for live data.",commodity:"Commodity",state:"State",district:"District (optional)",search:"Search prices",libraryTitle:"Crop library",reportsTitle:"Saved reports",noReports:"No reports saved yet.",loading:"Loading…",backendError:"Cannot connect to backend",backendHelp:"Check Flask is running on port 5000 and frontend/.env points to it.",assistantReady:"Voice assistant ready",assistantUnsupported:"Speech recognition is not supported in this browser. Try Chrome or Edge.",disclaimer:"Guidance only; confirm decisions with your local agriculture extension office.",place:"Place / village",soilType:"Soil type",acres:"Farm area (acres)",irrigationType:"Irrigation type",soilResources:"Government soil testing & soil health resources",soilPortal:"Soil Health Card portal — soil test results and nutrient recommendations",labPortal:"Karnataka Agriculture Department — soil and agricultural laboratories",marketSources:"Official Karnataka and Government of India price sources",rems:"Karnataka ReMS — agriculture market price information",enam:"e-NAM / AGMARKNET price dashboard",openData:"Karnataka Open Government Data — daily mandi price dataset",reportTitle:"CropWise Farm Report",farmDetails:"Farm & soil details",recommendationsTitle:"Crop recommendations",marketRecords:"Market records",additionalGuidance:"Additional guidance",printPdf:"Print / Save PDF"},
 kn:{dashboard:"ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",advisor:"ಬೆಳೆ ಸಲಹೆ",disease:"ರೋಗ ಪರಿಶೀಲನೆ",market:"ಮಾರುಕಟ್ಟೆ ಬೆಲೆ",library:"ಬೆಳೆ ಗ್ರಂಥಾಲಯ",reports:"ಉಳಿಸಿದ ವರದಿಗಳು",farms:"ಕೃಷಿ ನಿರ್ವಹಣೆ",welcome:"CropWise ಜೊತೆ ಉತ್ತಮ ಕೃಷಿ",subtitle:"ಉತ್ತಮ ನಿರ್ಧಾರಗಳಿಗಾಗಿ ಕೃಷಿ ಮಾಹಿತಿ.",weather:"ಸ್ಥಳೀಯ ಹವಾಮಾನ",recommend:"ಬೆಳೆ ಶಿಫಾರಸುಗಳು",soil:"ಮಣ್ಣು ಮತ್ತು ಹೊಲದ ಮಾಹಿತಿ",analyze:"ಸೂಕ್ತ ಬೆಳೆಗಳನ್ನು ಹುಡುಕಿ",save:"ವರದಿ ಉಳಿಸಿ",refresh:"ಮತ್ತೆ ಲೋಡ್ ಮಾಡಿ",language:"English",assistant:"ಧ್ವನಿ ಸಹಾಯಕ",assistantHint:"ಹವಾಮಾನ, ಬೆಳೆ, ಮಣ್ಣು ಅಥವಾ ಮಾರುಕಟ್ಟೆ ಬಗ್ಗೆ ಕೇಳಿ.",listening:"ಕೇಳುತ್ತಿದೆ…",speak:"ಮಾತನಾಡಿ",stop:"ನಿಲ್ಲಿಸಿ",temperature:"ತಾಪಮಾನ",humidity:"ಆರ್ದ್ರತೆ",rain:"ಮಳೆ",wind:"ಗಾಳಿ",ph:"ಮಣ್ಣಿನ pH",nitrogen:"ಸಾರಜನಕ (N)",phosphorus:"ರಂಜಕ (P)",potassium:"ಪೊಟ್ಯಾಸಿಯಂ (K)",rainfall:"ನಿರೀಕ್ಷಿತ ಮಳೆ (ಮಿಮೀ)",empty:"ಹೊಲದ ಮೌಲ್ಯಗಳನ್ನು ನೀಡಿ ಸಲಹೆ ಪಡೆಯಿರಿ.",diseaseTitle:"ಎಲೆಯ ಫೋಟೋ ಪರಿಶೀಲಿಸಿ",diseaseHint:"ಕ್ಯಾಮೆರಾ ಅಥವಾ ಸ್ಪಷ್ಟ ಎಲೆ ಫೋಟೋ ಬಳಸಿ. ರೋಗ ನಿರ್ಣಯಕ್ಕೆ AI ಮಾದರಿ ಅಗತ್ಯ.",choose:"ಫೋಟೋ ಆಯ್ಕೆಮಾಡಿ",analyzeImage:"ಚಿತ್ರ ವಿಶ್ಲೇಷಿಸಿ",marketTitle:"ಅಧಿಕೃತ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ",marketHint:"ಲೈವ್ ಮಾಹಿತಿಗೆ data.gov.in API ಕೀ ಮತ್ತು resource ID ಅಗತ್ಯ.",commodity:"ಬೆಳೆ",state:"ರಾಜ್ಯ",district:"ಜಿಲ್ಲೆ (ಐಚ್ಛಿಕ)",search:"ಬೆಲೆ ಹುಡುಕಿ",libraryTitle:"ಬೆಳೆ ಗ್ರಂಥಾಲಯ",reportsTitle:"ಉಳಿಸಿದ ವರದಿಗಳು",noReports:"ಇನ್ನೂ ವರದಿಗಳಿಲ್ಲ.",loading:"ಲೋಡ್ ಆಗುತ್ತಿದೆ…",backendError:"ಬ್ಯಾಕೆಂಡ್ ಸಂಪರ್ಕ ಸಾಧ್ಯವಾಗಲಿಲ್ಲ",backendHelp:"Flask port 5000 ನಲ್ಲಿ ಚಾಲನೆಯಲ್ಲಿದೆಯೇ ಮತ್ತು frontend/.env ಸರಿಯಿದೆಯೇ ನೋಡಿ.",assistantReady:"ಧ್ವನಿ ಸಹಾಯಕ ಸಿದ್ಧ",assistantUnsupported:"ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆ ಇಲ್ಲ. Chrome ಅಥವಾ Edge ಪ್ರಯತ್ನಿಸಿ.",disclaimer:"ಇದು ಸಾಮಾನ್ಯ ಮಾರ್ಗದರ್ಶನ; ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿಗಳ ಸಲಹೆ ಪಡೆಯಿರಿ.",place:"ಸ್ಥಳ / ಗ್ರಾಮ",soilType:"ಮಣ್ಣಿನ ಪ್ರಕಾರ",acres:"ಕೃಷಿ ಭೂಮಿ (ಎಕರೆ)",irrigationType:"ನೀರಾವರಿ ಪ್ರಕಾರ",soilResources:"ಸರ್ಕಾರಿ ಮಣ್ಣು ಪರೀಕ್ಷೆ ಮತ್ತು ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಸಂಪನ್ಮೂಲಗಳು",soilPortal:"ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಪೋರ್ಟಲ್ — ಮಣ್ಣು ಪರೀಕ್ಷೆ ಮತ್ತು ಪೋಷಕಾಂಶ ಸಲಹೆ",labPortal:"ಕರ್ನಾಟಕ ಕೃಷಿ ಇಲಾಖೆ — ಮಣ್ಣು ಮತ್ತು ಕೃಷಿ ಪ್ರಯೋಗಾಲಯಗಳು",marketSources:"ಕರ್ನಾಟಕ ಮತ್ತು ಭಾರತ ಸರ್ಕಾರದ ಅಧಿಕೃತ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಮೂಲಗಳು",rems:"ಕರ್ನಾಟಕ ReMS — ಕೃಷಿ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಮಾಹಿತಿ",enam:"e-NAM / AGMARKNET ಬೆಲೆ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",openData:"ಕರ್ನಾಟಕ ಮುಕ್ತ ಸರ್ಕಾರಿ ಡೇಟಾ — ದೈನಂದಿನ ಮಂಡಿ ಬೆಲೆಗಳು",reportTitle:"CropWise ಕೃಷಿ ವರದಿ",farmDetails:"ಹೊಲ ಮತ್ತು ಮಣ್ಣಿನ ವಿವರಗಳು",recommendationsTitle:"ಬೆಳೆ ಶಿಫಾರಸುಗಳು",marketRecords:"ಮಾರುಕಟ್ಟೆ ದಾಖಲೆಗಳು",additionalGuidance:"ಹೆಚ್ಚುವರಿ ಮಾರ್ಗದರ್ಶನ",printPdf:"ಮುದ್ರಿಸಿ / PDF ಉಳಿಸಿ"}
};
const nav = [
 ["dashboard","Dashboard",Activity],["farms","Farm Management",Building2],["advisor","Crop Advisor",Sprout],["disease","Disease Check",Camera],["market","Mandi Prices",ShoppingBasket],["library","Crop Library",Leaf],["reports","Saved Reports",Save]
];
function ReportDetails({details,lang="en"}){
 let data=null;try{data=JSON.parse(details)}catch{}
 if(!data||typeof data!=="object")return <p className="report-summary">{details}</p>;
 const inputs=data.inputs||data.farm_details||{};
 const results=data.recommendations||data.results||[];
 return <div className="report-details">
  {Object.keys(inputs).length>0&&<><h4>{lang==="kn"?"ಹೊಲ ಮತ್ತು ಮಣ್ಣಿನ ವಿವರಗಳು":"Farm & soil details"}</h4><div className="report-metrics">{Object.entries(inputs).map(([k,v])=><div key={k}><span>{k.replace(/([A-Z])/g," $1").replaceAll("_"," ")}</span><b>{String(v)}</b></div>)}</div></>}
  {results.length>0&&<><h4>{lang==="kn"?"ಬೆಳೆ ಶಿಫಾರಸುಗಳು":"Crop recommendations"}</h4><div className="report-crop-list">{results.map((r,i)=><div className="report-crop" key={r.name||i}><span className="report-rank">{i+1}</span><div><b>{r.name||"Recommendation"}</b><p>{r.note||r.reason||"Review local crop conditions before planting."}</p></div>{r.match!=null&&<strong>{r.match}% match</strong>}</div>)}</div></>}
  {data.weather&&<><h4>{lang==="kn"?"ಹವಾಮಾನ ಮಾಹಿತಿ":"Weather snapshot"}</h4><p>{typeof data.weather==="string"?data.weather:JSON.stringify(data.weather)}</p></>}
  {data.cause&&<><h4>{lang==="kn"?"ಸಂಭಾವ್ಯ ಕಾರಣ":"Possible cause"}</h4><p>{data.cause}</p></>}
  {data.prevention?.length>0&&<><h4>{lang==="kn"?"ತಡೆಗಟ್ಟುವಿಕೆ":"Prevention"}</h4><ul>{data.prevention.map((item,i)=><li key={i}>{item}</li>)}</ul></>}
  {data.treatment?.length>0&&<><h4>{lang==="kn"?"ಸಂಭಾವ್ಯ ಚಿಕಿತ್ಸೆ / ಮುಂದಿನ ಕ್ರಮಗಳು":"Possible treatment / next steps"}</h4><ul>{data.treatment.map((item,i)=><li key={i}>{item}</li>)}</ul></>}
  {data.guidance?.length>0&&<><h4>Additional guidance</h4><ul>{data.guidance.map((item,i)=><li key={i}>{item}</li>)}</ul></>}
  {Array.isArray(data.records)&&data.records.length>0&&<><h4>Market records ({data.records.length})</h4><div className="table-wrap"><table><thead><tr>{Object.keys(data.records[0]).slice(0,6).map(k=><th key={k}>{k.replaceAll("_"," ")}</th>)}</tr></thead><tbody>{data.records.slice(0,20).map((row,i)=><tr key={i}>{Object.keys(data.records[0]).slice(0,6).map(k=><td key={k}>{String(row[k]??"—")}</td>)}</tr>)}</tbody></table></div></>}
  {Object.entries(data).filter(([k,v])=>!(["inputs","farm_details","recommendations","results","weather","guidance","prevention","treatment","records","note","disclaimer"].includes(k))&&typeof v!=="object").length>0&&<><h4>Report details</h4><div className="report-metrics">{Object.entries(data).filter(([k,v])=>!(["inputs","farm_details","recommendations","results","weather","guidance","prevention","treatment","records","note","disclaimer"].includes(k))&&typeof v!=="object").map(([k,v])=><div key={k}><span>{k.replace(/([A-Z])/g," $1").replaceAll("_"," ")}</span><b>{String(v)}</b></div>)}</div></>}
  {data.note&&<p className="fine-print">{data.note}</p>}
  {data.disclaimer&&<p className="fine-print">{data.disclaimer}</p>}
  {Object.keys(inputs).length===0&&results.length===0&&Object.keys(data).length===0&&<p className="report-summary">{details}</p>}
 </div>
}

function escapeHtml(value){return String(value??"—").replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;", "'":"&#39;"}[ch]));}
function printableReportHtml(report, lang){
 let data={}; try{data=JSON.parse(report.details||"{}")}catch{data={summary:report.details||""}}
 const kn=lang==="kn", heading=kn?"CropWise ಕೃಷಿ ವರದಿ":"CropWise Farm Report";
 const labels={inputs:kn?"ಹೊಲ ಮತ್ತು ಮಣ್ಣಿನ ವಿವರಗಳು":"Farm & soil details",recommendations:kn?"ಬೆಳೆ ಶಿಫಾರಸುಗಳು":"Crop recommendations",weather:kn?"ಹವಾಮಾನ ಮಾಹಿತಿ":"Weather snapshot",records:kn?"ಮಾರುಕಟ್ಟೆ ದಾಖಲೆಗಳು":"Market records",cause:kn?"ಸಂಭಾವ್ಯ ಕಾರಣ":"Possible cause",prevention:kn?"ತಡೆಗಟ್ಟುವಿಕೆ":"Prevention",treatment:kn?"ಚಿಕಿತ್ಸೆ / ಮುಂದಿನ ಕ್ರಮಗಳು":"Treatment / next steps",guidance:kn?"ಹೆಚ್ಚುವರಿ ಮಾರ್ಗದರ್ಶನ":"Additional guidance"};
 const section=(title,body)=>`<section><h3>${escapeHtml(title)}</h3>${body}</section>`;
 let html=`<h1>${heading}</h1><h2>${escapeHtml(report.title)}</h2><p class="meta">${escapeHtml(new Date(report.created_at).toLocaleString())} · ${escapeHtml(report.kind)}</p>`;
 const inputs=data.inputs||data.farm_details;
 if(inputs&&typeof inputs==="object") html+=section(labels.inputs,`<table>${Object.entries(inputs).map(([k,v])=>`<tr><th>${escapeHtml(k.replace(/([A-Z])/g," $1").replaceAll("_"," "))}</th><td>${escapeHtml(v)}</td></tr>`).join("")}</table>`);
 const recs=data.recommendations||data.results;
 if(Array.isArray(recs)&&recs.length) html+=section(labels.recommendations,`<table><tr><th>#</th><th>Crop</th><th>Match</th><th>Notes</th></tr>${recs.map((r,i)=>`<tr><td>${i+1}</td><td>${escapeHtml(r.name)}</td><td>${escapeHtml(r.match==null?"—":r.match+"%")}</td><td>${escapeHtml(r.note||r.reason||r.water_demand_note||"")}</td></tr>`).join("")}</table>`);
 if(Array.isArray(data.records)&&data.records.length){const cols=Object.keys(data.records[0]).slice(0,8);html+=section(labels.records,`<table><tr>${cols.map(k=>`<th>${escapeHtml(k.replaceAll("_"," "))}</th>`).join("")}</tr>${data.records.slice(0,40).map(row=>`<tr>${cols.map(k=>`<td>${escapeHtml(row[k])}</td>`).join("")}</tr>`).join("")}</table>`)}
 for(const key of ["cause","prevention","treatment","guidance"]){const v=data[key];if(v)html+=section(labels[key],Array.isArray(v)?`<ul>${v.map(x=>`<li>${escapeHtml(x)}</li>`).join("")}</ul>`:`<p>${escapeHtml(v)}</p>`)}
 const excluded=new Set(["inputs","farm_details","recommendations","results","records","cause","prevention","treatment","guidance"]);
 const extras=Object.entries(data).filter(([k,v])=>!excluded.has(k)&&v!=null&&typeof v!=="object");
 if(extras.length)html+=section(kn?"ವರದಿ ವಿವರಗಳು":"Report details",`<table>${extras.map(([k,v])=>`<tr><th>${escapeHtml(k.replace(/([A-Z])/g," $1").replaceAll("_"," "))}</th><td>${escapeHtml(v)}</td></tr>`).join("")}</table>`);
 if(data.disclaimer)html+=`<p class="meta">${escapeHtml(data.disclaimer)}</p>`;
 return `<!doctype html><html lang="${kn?"kn":"en"}"><head><meta charset="utf-8"><title>${escapeHtml(report.title)}</title><style>body{font:15px Arial,sans-serif;max-width:900px;margin:36px auto;padding:0 18px;color:#20362b}h1{color:#17683f}h2{margin-bottom:4px}h3{color:#17683f;margin-bottom:8px}section{margin:22px 0;break-inside:avoid}table{border-collapse:collapse;width:100%}td,th{border:1px solid #cdd8d0;padding:8px;text-align:left;vertical-align:top}th{background:#f2f7f3}.meta{color:#66776d;white-space:pre-wrap}@media print{button{display:none}}</style></head><body>${html}<p class="meta">${kn?"ಸಾಮಾನ್ಯ ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ. ಮುಖ್ಯ ನಿರ್ಧಾರಗಳಿಗೆ ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.":"General guidance only. Confirm important decisions with local agricultural experts."}</p><script>window.onload=()=>window.print()<\/script></body></html>`;
}

function App(){
 const [lang,setLang]=useState("en"), [page,setPage]=useState("dashboard"), [weather,setWeather]=useState(null), [weatherError,setWeatherError]=useState(""), [backendError,setBackendError]=useState(""), [loadingWeather,setLoadingWeather]=useState(false);
 const [token,setToken]=useState(()=>localStorage.getItem("cropwise_token")||"");
 const [authMode,setAuthMode]=useState("login");
 const [authForm,setAuthForm]=useState({name:"",email:"",password:""});
 const [authError,setAuthError]=useState("");
 const [authBusy,setAuthBusy]=useState(false);
 const [coords,setCoords]=useState({lat:null,lon:null,source:"not-set"}), [locationMessage,setLocationMessage]=useState("Use My Location to fetch weather for your current coordinates.");
 const [form,setForm]=useState({place:"",soilType:"Black soil",acres:1,irrigationType:"Rain-fed",ph:6.5,nitrogen:70,phosphorus:45,potassium:40,rainfall:120,temperature:25}), [recommendations,setRecommendations]=useState([]), [recommendError,setRecommendError]=useState(""), [busy,setBusy]=useState(false);
 const [image,setImage]=useState(null),[disease,setDisease]=useState(null),[diseaseError,setDiseaseError]=useState(""),[cameraOpen,setCameraOpen]=useState(false),[cameraError,setCameraError]=useState("");
 const videoRef=useRef(null), canvasRef=useRef(null), cameraStreamRef=useRef(null), uploadRef=useRef(null);
 const [marketForm,setMarketForm]=useState({commodity:"Tomato",state:"Karnataka",district:""}),[market,setMarket]=useState(null),[marketError,setMarketError]=useState("");
 const [crops,setCrops]=useState([]),[reports,setReports]=useState([]),[reportError,setReportError]=useState("");
 const [farms,setFarms]=useState([]),[activeFarmId,setActiveFarmId]=useState(()=>localStorage.getItem("cropwise_active_farm")||"");
 const [farmForm,setFarmForm]=useState({farm_name:"",location:"",state:"Karnataka",district:"",acres:"",latitude:"",longitude:"",soil_type:"Black soil",irrigation_type:"Rain-fed"});
 const [farmError,setFarmError]=useState(""),[farmMessage,setFarmMessage]=useState(""),[farmBusy,setFarmBusy]=useState(false),[editingFarmId,setEditingFarmId]=useState(null);
 const [voiceText,setVoiceText]=useState(""),[listening,setListening]=useState(false),[voiceMessage,setVoiceMessage]=useState("");
 const t=translations[lang];
 const api=useCallback(async(path,options={})=>{
  let res;
  const headers={...(options.headers||{})};
  if(token)headers.Authorization=`Bearer ${token}`;
  try{
    res=await fetch(`${API}${path}`,{...options,headers});
  }catch(e){
    throw new Error(`Cannot reach ${API}. ${e.message}`);
  }
  let data;
  try{data=await res.json()}catch{
    throw new Error(`Server returned non-JSON response (${res.status}).`);
  }
  if(!res.ok)throw new Error(data.error||data.message||`Request failed (${res.status})`);
  return data;

},[token]);

 const submitAuth=async(e)=>{
  e.preventDefault();
  setAuthBusy(true);
  setAuthError("");
  try{
   const endpoint=authMode==="login"?"/api/auth/login":"/api/auth/register";
   const payload=authMode==="login"?{email:authForm.email,password:authForm.password}:authForm;
   const data=await api(endpoint,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
   if(authMode==="register"){
    setAuthMode("login");
    setAuthError("Registration successful. Please log in.");
    setAuthForm({...authForm,password:""});
   }else{
    if(!data.access_token)throw new Error("Login response did not include an access token.");
    localStorage.setItem("cropwise_token",data.access_token);
    setToken(data.access_token);
    setAuthForm({name:"",email:"",password:""});
   }
  }catch(err){setAuthError(err.message)}
  finally{setAuthBusy(false)}
 };

 const logout=()=>{
  localStorage.removeItem("cropwise_token");
  setToken("");
  setReports([]);
  setWeather(null);
  setRecommendations([]);
  setPage("dashboard");
 };

 const loadWeather=useCallback(async(nextCoords=coords)=>{
  setLoadingWeather(true);
  setWeatherError("");
  setBackendError("");
  try{
   if(nextCoords.lat==null||nextCoords.lon==null){
    throw new Error("Location coordinates are missing. Click Use My Location first.");
   }
   const d=await api("/api/weather/current",{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({
     latitude:Number(nextCoords.lat),
     longitude:Number(nextCoords.lon)
    })
   });
   const weatherData=d.data||d.weather||d;
   if(!weatherData||(!weatherData.current&&!weatherData.daily)){
    throw new Error(d.message||"Weather service returned an unexpected response. Check the Flask weather API response.");
   }
   setWeather(weatherData);
  }catch(e){
   setWeatherError(e.message);
   setBackendError(e.message);
  }finally{
   setLoadingWeather(false);
  }
 },[api,coords]);
 const useMyLocation=()=>{if(!navigator.geolocation){setLocationMessage("Geolocation is not supported by this browser.");return}setLocationMessage("Requesting location permission…");navigator.geolocation.getCurrentPosition(pos=>{const next={lat:Number(pos.coords.latitude.toFixed(5)),lon:Number(pos.coords.longitude.toFixed(5)),source:"device"};setCoords(next);setLocationMessage(`Using your device location: ${next.lat}, ${next.lon}`);loadWeather(next)},err=>setLocationMessage(err.code===1?"Location permission was denied. Allow location access in your browser and retry.":"Could not get your location. Check device location services and retry."),{enableHighAccuracy:true,timeout:12000,maximumAge:60000})};
 const stopCamera=()=>{cameraStreamRef.current?.getTracks().forEach(track=>track.stop());cameraStreamRef.current=null;setCameraOpen(false)};
 const openCamera=async()=>{setCameraError("");if(!navigator.mediaDevices?.getUserMedia){setCameraError("Camera access is unavailable here. Open this site in Chrome/Edge on localhost or HTTPS, or choose an image file.");return}try{const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:"environment"}},audio:false});cameraStreamRef.current=stream;setCameraOpen(true);setTimeout(()=>{if(videoRef.current){videoRef.current.srcObject=stream;videoRef.current.play().catch(()=>{})}},50)}catch(err){setCameraError(`Could not open camera: ${err.message}. Allow camera permission or use Choose photo.`)}};
 const capturePhoto=()=>{const video=videoRef.current,canvas=canvasRef.current;if(!video||!canvas||!video.videoWidth){setCameraError("Camera is still starting. Try again in a moment.");return}canvas.width=video.videoWidth;canvas.height=video.videoHeight;canvas.getContext("2d").drawImage(video,0,0,canvas.width,canvas.height);canvas.toBlob(blob=>{if(blob){setImage(new File([blob],`cropwise-leaf-${Date.now()}.jpg`,{type:"image/jpeg"}));setDisease(null);setDiseaseError("");stopCamera()}},"image/jpeg",0.92)};
 useEffect(()=>()=>{cameraStreamRef.current?.getTracks().forEach(track=>track.stop())},[]);
 const loadCrops=useCallback(async()=>{try{const d=await api("/api/crops");setCrops(d.crops||[])}catch(e){setBackendError(e.message)}},[api]);
 const loadReports=useCallback(async()=>{try{const d=await api("/api/reports");setReports(d.reports||[])}catch(e){setReportError(e.message)}},[api]);
 useEffect(()=>{if(token)loadReports()},[token,loadReports]);
 const current=weather?.current;
 const runRecommend=async(e)=>{e?.preventDefault();setBusy(true);setRecommendError("");try{const d=await api("/api/recommend",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(form)});setRecommendations(d.recommendations||[])}catch(e){setRecommendError(e.message)}finally{setBusy(false)}};
 const saveReport=async(title,kind,details)=>{try{await api("/api/reports",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({title,kind,details})});await loadReports();setVoiceMessage("Report saved.")}catch(e){setReportError(e.message)}};
 const analyzeImage=async(e)=>{e?.preventDefault();if(!image){setDiseaseError("Please choose a leaf photo first.");return}setDisease(null);setDiseaseError("");const fd=new FormData();fd.append("image",image);try{const d=await api("/api/disease/analyze",{method:"POST",body:fd});setDisease(d)}catch(e){setDiseaseError(e.message);if(e.message.includes("not configured"))setDisease({status:"not_configured",message:e.message})}};
 const searchMarket=async(e)=>{e?.preventDefault();setMarket(null);setMarketError("");const q=new URLSearchParams();Object.entries(marketForm).forEach(([k,v])=>{if(v.trim())q.set(k,v.trim())});try{setMarket(await api(`/api/market?${q.toString()}`))}catch(e){setMarketError(e.message)}};
 const speak=(text)=>{if(!("speechSynthesis" in window)){setVoiceMessage("Speech output is not supported by this browser.");return}window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(text);u.lang=lang==="kn"?"kn-IN":"en-IN";window.speechSynthesis.speak(u)};
 const voiceReply=(spoken)=>{
   const q=spoken.toLowerCase().replace(/[^\p{L}\p{N}\s.]/gu," ").trim();
   let answer;
   if(/^(hi|hello|hey|namaste|ನಮಸ್ಕಾರ)\b/.test(q)) answer="Hello! I'm your CropWise farm assistant. I can explain your current weather, crop suggestions, soil inputs, plant-health checks, or mandi prices. What would you like to know?";
   else if(/thank|ಧನ್ಯವಾದ/.test(q)) answer="You're welcome! Tell me what crop you're growing and your main concern, and I'll help you work through the next step.";
   else if(/weather|ಹವಾಮಾನ|temperature|humidity|rain|ಮಳೆ|ಗಾಳಿ/.test(q)) answer=current?`Your latest weather reading is ${current.temperature_2m} degrees Celsius, humidity is ${current.relative_humidity_2m} percent, wind is ${current.wind_speed_10m} kilometres per hour, and recorded precipitation is ${current.precipitation} millimetres. ${coords.source==="device"?`These readings use your device coordinates, ${coords.lat}, ${coords.lon}.`:"These readings use the currently selected/default coordinates. Choose Use My Location for local readings."}`:"I don't have a weather reading yet. Open Dashboard and select Use My Location, then ask me again.";
   else if(/recommend|which crop|what crop|grow|plant|ಬೆಳೆ|rice|ragi|maize|cotton|groundnut|chickpea/.test(q)) answer=recommendations.length?`Based on the field values you entered, the leading suggestion is ${recommendations[0].name}, with a ${recommendations[0].match} percent range match. ${recommendations[0].note} The next options are ${recommendations.slice(1).map(x=>x.name).join(" and ")||"not available yet"}. This is a preliminary rule-based guide, not a guarantee of yield. Would you like me to explain the soil and rainfall factors?`:`I can help choose a crop. Open Crop Advisor, enter your soil pH, NPK, rainfall and temperature, and press Find suitable crops. Then ask me which result fits your field.`;
   else if(/soil|ph|nitrogen|phosphorus|potassium|ಮಣ್ಣು|fertili[sz]er|nutrient/.test(q)) answer=`Your current advisor inputs are soil type ${form.soilType}, pH ${form.ph}, nitrogen ${form.nitrogen}, phosphorus ${form.phosphorus}, and potassium ${form.potassium}. ${Number(form.ph)<5.5?"This pH is acidic for several common crops; consider a soil test before adjusting it.":Number(form.ph)>7.5?"This pH is alkaline for several common crops; check nutrient availability with a soil test.":"This pH is within a commonly useful range for several crops, but crop suitability also depends on local conditions."} Avoid applying fertilizer or lime based only on this estimate; use a soil test for rates.`;
   else if(/market|price|mandi|sell|ಮಾರುಕಟ್ಟೆ|ಬೆಲೆ/.test(q)) answer=market?.records?.length?`The last mandi search returned ${market.count} records for ${marketForm.commodity} in ${marketForm.state}. Open Mandi Prices to review market-wise prices and dates. Check the record date before deciding where to sell.`:`I can help interpret mandi prices, but I don't have verified live market records loaded yet. Open Mandi Prices and search your commodity and state. If the official source isn't configured, the app will tell you rather than invent a price.`;
   else if(/disease|leaf|yellow|spot|pest|ರೋಗ|ಎಲೆ/.test(q)) answer=disease?.status==="ok"?`The configured image model labelled the photo as ${disease.diagnosis}, with ${Math.round((disease.confidence||0)*100)} percent confidence. Image predictions can be wrong. Compare symptoms on several leaves and confirm with a local agriculture officer before treating the crop.`:"For a plant-health check, open Disease Check and capture a sharp photo of the affected leaf. A real diagnosis requires the configured image model; I won't guess a disease from a voice question alone.";
   else if(/report|save|download|print/.test(q)) answer="After you run a crop recommendation, press Save report. Open Saved Reports to review the field inputs and crop results, then use Print / Save PDF to export a readable report.";
   else if(/help|what can you do|options/.test(q)) answer="I can explain weather readings, interpret the crop suggestions you generated, walk you through soil inputs, explain a returned plant-disease prediction, help interpret verified mandi records, and explain saved reports. Ask me a specific question, such as 'Why is ragi recommended?'";
   else answer=`I heard: “${spoken}”. I can answer questions about the data currently loaded in CropWise, but I don't have a general-purpose AI language model connected in this build. Try asking about weather, your crop results, soil pH, a disease result, mandi prices, or saved reports.`;
   if(lang==="kn"){
     if(/ಹವಾಮಾನ|ಮಳೆ|ತಾಪಮಾನ|ಗಾಳಿ/.test(q)) answer=current?`ಪ್ರಸ್ತುತ ತಾಪಮಾನ ${current.temperature_2m} ಡಿಗ್ರಿ ಸೆಲ್ಸಿಯಸ್, ಆರ್ದ್ರತೆ ${current.relative_humidity_2m} ಶೇಕಡಾ. ಮಳೆ ${current.precipitation} ಮಿಮೀ. ನಿಮ್ಮ ಹೊಲಕ್ಕೆ ಸರಿಯಾದ ಸಲಹೆಗಾಗಿ ಸ್ಥಳದ ಹವಾಮಾನವನ್ನು ಪರಿಶೀಲಿಸಿ.`:"ಹವಾಮಾನ ಮಾಹಿತಿ ಇನ್ನೂ ಲಭ್ಯವಿಲ್ಲ. ಮೊದಲು ನಿಮ್ಮ ಸ್ಥಳವನ್ನು ಆಯ್ಕೆಮಾಡಿ.";
     else if(/ಬೆಳೆ|ರಾಗಿ|ಭತ್ತ|ಮೆಕ್ಕೆಜೋಳ|ಹತ್ತಿ|ಶೇಂಗಾ|ಕಡಲೆ/.test(q)) answer=recommendations.length?`ನೀವು ನೀಡಿದ ಹೊಲದ ಮಾಹಿತಿಯ ಆಧಾರದ ಮೇಲೆ ${recommendations[0].kn||recommendations[0].name} ಪ್ರಮುಖ ಶಿಫಾರಸು. ${recommendations[0].note} ಇದು ಪ್ರಾಥಮಿಕ ಸಲಹೆ ಮಾತ್ರ; ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿಯ ಸಲಹೆಯನ್ನೂ ಪಡೆಯಿರಿ.`:"ಬೆಳೆ ಸಲಹೆ ಪಡೆಯಲು Crop Advisor ತೆರೆಯಿರಿ, ಮಣ್ಣಿನ pH, NPK, ಮಳೆ ಮತ್ತು ತಾಪಮಾನ ನಮೂದಿಸಿ, ನಂತರ ಸೂಕ್ತ ಬೆಳೆಗಳನ್ನು ಹುಡುಕಿ.";
     else if(/ಮಣ್ಣು|ಪಿಎಚ್|ಸಾರಜನಕ|ರಂಜಕ|ಪೊಟ್ಯಾಸಿಯಂ|ಗೊಬ್ಬರ/.test(q)) answer=`ನಿಮ್ಮ ಮಣ್ಣಿನ pH ${form.ph}, ಸಾರಜನಕ ${form.nitrogen}, ರಂಜಕ ${form.phosphorus}, ಪೊಟ್ಯಾಸಿಯಂ ${form.potassium}. ಸರಿಯಾದ ಗೊಬ್ಬರ ಪ್ರಮಾಣಕ್ಕಾಗಿ ಮಣ್ಣು ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.`;
     else if(/ಮಾರುಕಟ್ಟೆ|ಬೆಲೆ|ಮಂಡಿ/.test(q)) answer=market?.records?.length?`ನಿಮ್ಮ ಹುಡುಕಾಟದಲ್ಲಿ ${market.count} ಮಾರುಕಟ್ಟೆ ದಾಖಲೆಗಳು ಬಂದಿವೆ. ಬೆಲೆ ನಿರ್ಧಾರ ಮಾಡುವ ಮೊದಲು ಮಾರುಕಟ್ಟೆ ಮತ್ತು ದಿನಾಂಕ ಪರಿಶೀಲಿಸಿ.`:"ಲೈವ್ ಮಂಡಿ ಬೆಲೆಗಳು ಇನ್ನೂ ಲೋಡ್ ಆಗಿಲ್ಲ. ಅಧಿಕೃತ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಲಿಂಕ್ ತೆರೆಯಿರಿ ಮತ್ತು ದಿನಾಂಕ ಪರಿಶೀಲಿಸಿ.";
     else if(/ರೋಗ|ಎಲೆ|ಕೀಟ/.test(q)) answer=disease?.diagnosis?`ಚಿತ್ರದ ಮಾದರಿ ${disease.diagnosis} ಎಂದು ಸೂಚಿಸಿದೆ. ಇದು ಖಚಿತ ರೋಗನಿರ್ಣಯವಲ್ಲ. ಚಿಕಿತ್ಸೆಗೂ ಮೊದಲು ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರಿಂದ ದೃಢೀಕರಿಸಿ.`:"ಸಸ್ಯ ರೋಗ ಪರಿಶೀಲಿಸಲು Disease Check ತೆರೆಯಿರಿ ಮತ್ತು ಎಲೆಯ ಸ್ಪಷ್ಟ ಚಿತ್ರ ತೆಗೆದುಕೊಳ್ಳಿ. AI ಮಾದರಿ ಲಭ್ಯವಿದ್ದಾಗ ಮಾತ್ರ ಚಿತ್ರ ಆಧಾರಿತ ಅಂದಾಜು ನೀಡಬಹುದು.";
     else if(/ನಮಸ್ಕಾರ|ಧನ್ಯವಾದ|ಸಹಾಯ/.test(q)) answer=/ಧನ್ಯವಾದ/.test(q)?"ಸ್ವಾಗತ! ಯಾವ ಬೆಳೆ ಬೆಳೆಸುತ್ತಿದ್ದೀರಿ ಮತ್ತು ಯಾವ ಸಮಸ್ಯೆ ಇದೆ ಎಂದು ಹೇಳಿ.":"ನಮಸ್ಕಾರ! ನಾನು ಹವಾಮಾನ, ಬೆಳೆ ಶಿಫಾರಸು, ಮಣ್ಣು, ಸಸ್ಯ ರೋಗ ಮತ್ತು ಮಂಡಿ ಬೆಲೆಗಳ ಬಗ್ಗೆ ಸಹಾಯ ಮಾಡಬಹುದು. ನಿಮಗೆ ಯಾವ ಮಾಹಿತಿ ಬೇಕು?";
     else answer="ನಾನು CropWise ನಲ್ಲಿ ಲಭ್ಯವಿರುವ ಹವಾಮಾನ, ಬೆಳೆ ಶಿಫಾರಸು, ಮಣ್ಣು, ರೋಗ ಪರಿಶೀಲನೆ ಮತ್ತು ಮಂಡಿ ಬೆಲೆ ಮಾಹಿತಿಯಲ್ಲಿ ಸಹಾಯ ಮಾಡಬಹುದು. ನಿರ್ದಿಷ್ಟ ಪ್ರಶ್ನೆ ಕೇಳಿ.";
   }
   setVoiceMessage(answer);speak(answer)
 };
 const startVoice=()=>{const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){setVoiceMessage(t.assistantUnsupported);return}const r=new SR();r.lang=lang==="kn"?"kn-IN":"en-IN";r.interimResults=false;r.onresult=(e)=>{const text=e.results[0][0].transcript;setVoiceText(text);voiceReply(text)};r.onerror=(e)=>setVoiceMessage(`Speech recognition error: ${e.error}`);r.onend=()=>setListening(false);setListening(true);r.start()};
 const sayDashboard=()=>{if(!current){speak("Weather is still loading.");return}speak(`Current weather is ${current.temperature_2m} degrees Celsius, humidity ${current.relative_humidity_2m} percent.`)};
 const content=useMemo(()=>({
 dashboard:<>
  <section className="hero"><div><span className="eyebrow">SMART FARMING • ಕನ್ನಡ / ENGLISH</span><h1>{t.welcome}</h1><p>{t.subtitle}</p><button className="button light" onClick={()=>setPage("advisor")}><Sprout size={17}/> {t.analyze}</button></div><div className="hero-art"><div className="sun"></div><div className="field f1"></div><div className="field f2"></div><div className="field f3"></div><Sprout className="hero-leaf" size={76}/></div></section>
  {backendError&&<div className="alert error"><AlertTriangle size={18}/><div><b>{t.backendError}</b><p>{backendError}</p><small>{t.backendHelp}</small></div><button className="icon-button" onClick={loadWeather}><RefreshCw size={16}/></button></div>}
  <div className="section-head"><div><h2>{t.weather}</h2><p>Open-Meteo · device GPS coordinates when permission is granted</p><p>{locationMessage}</p>{coords.lat!=null&&<p>Latitude: {coords.lat} · Longitude: {coords.lon}</p>}</div><div className="weather-actions"><button className="button secondary" onClick={useMyLocation}>Use My Location</button><button className="button secondary" onClick={()=>loadWeather()}><RefreshCw size={15}/>{t.refresh}</button></div></div>
  <div className="weather-grid">
   <div className="weather-main"><div className="weather-top"><CloudSun size={36}/><span>Current conditions</span></div>{loadingWeather?<p>{t.loading}</p>:current?<><div className="temperature">{current.temperature_2m}<sup>°C</sup></div><p>Updated {current.time?.replace("T"," ")}</p><div className="weather-stats"><div><Droplets/><b>{current.relative_humidity_2m}%</b><span>{t.humidity}</span></div><div><Wind/><b>{current.wind_speed_10m} km/h</b><span>{t.wind}</span></div><div><CloudSun/><b>{current.precipitation} mm</b><span>{t.rain}</span></div></div></>:<p>{weatherError||"Weather unavailable."}</p>}</div>
   <div className="forecast"><h3>3-day outlook</h3>{weather?.daily?.time?.map((d,i)=><div className="forecast-row" key={d}><span>{d}</span><span>{weather.daily.temperature_2m_min[i]}° / {weather.daily.temperature_2m_max[i]}°C</span><b>{weather.daily.precipitation_probability_max[i]}% rain</b></div>)}</div>
  </div>
  <div className="cards-grid"><button className="feature-card" onClick={()=>setPage("farms")}><div className="feature-icon green"><Building2/></div><h3>Farm Management</h3><p>{farms.length} farm(s) saved. Manage your farm profiles and active farm.</p><span>Manage farms →</span></button><button className="feature-card" onClick={()=>setPage("advisor")}><div className="feature-icon green"><Sprout/></div><h3>{t.recommend}</h3><p>Compare soil pH, NPK, temperature and rainfall with crop suitability ranges.</p><span>Open advisor →</span></button><button className="feature-card" onClick={()=>setPage("disease")}><div className="feature-icon orange"><Camera/></div><h3>{t.diseaseTitle}</h3><p>Upload or capture a leaf photo and connect a plant disease image model.</p><span>Check a leaf →</span></button><button className="feature-card" onClick={()=>setPage("market")}><div className="feature-icon blue"><ShoppingBasket/></div><h3>{t.marketTitle}</h3><p>Search official mandi records when the government API is configured.</p><span>Search prices →</span></button></div>
 </>,
 advisor:<><div className="page-heading"><span className="eyebrow">FIELD PLANNER</span><h1>{t.advisor}</h1><p>Enter measured values for a transparent baseline recommendation.</p></div><div className="two-col"><form className="panel form-panel" onSubmit={runRecommend}><h2><FlaskConical/> {t.soil}</h2><div className="form-grid">
 <label>{t.place}<input value={form.place} onChange={e=>setForm({...form,place:e.target.value})} placeholder="e.g. Vijayapura" /></label>
 <label>{t.soilType}<select value={form.soilType} onChange={e=>setForm({...form,soilType:e.target.value})}><option>Black soil</option><option>Red soil</option><option>Alluvial soil</option><option>Clay soil</option><option>Sandy soil</option><option>Loamy soil</option><option>Laterite soil</option></select></label>
 <label>{t.acres}<input type="number" min="0.1" step="0.1" value={form.acres} onChange={e=>setForm({...form,acres:e.target.value})} required /></label>
 <label>{t.irrigationType}<select value={form.irrigationType} onChange={e=>setForm({...form,irrigationType:e.target.value})}><option>Rain-fed</option><option>Drip</option><option>Sprinkler</option><option>Canal</option><option>Borewell</option><option>Flood / furrow</option><option>Mixed</option></select></label>
 {[["ph",t.ph,"0.1"],["nitrogen",t.nitrogen,"1"],["phosphorus",t.phosphorus,"1"],["potassium",t.potassium,"1"],["rainfall",t.rainfall,"1"],["temperature",t.temperature,"0.5"]].map(([k,label,step])=><label key={k}>{label}<input type="number" step={step} value={form[k]} onChange={e=>setForm({...form,[k]:e.target.value})} required min={k==="ph"?0:-10} max={k==="ph"?14:k==="temperature"?60:2000}/></label>)}
 </div><button className="button primary" disabled={busy}>{busy?<RefreshCw className="spin"/>:<Sprout/>}{busy?t.loading:t.analyze}</button>{recommendError&&<p className="error-text">{recommendError}</p>}<p className="fine-print">{t.disclaimer}</p><div className="official-links"><b>{t.soilResources}</b><a href="https://soilhealth.dac.gov.in/" target="_blank" rel="noreferrer">{t.soilPortal} ↗</a><a href="https://www.india.gov.in/category/infrastructure-industries/subcategory/agri-industries/details/agricultural-laboratories-of-karnataka-state-department-of-agriculture" target="_blank" rel="noreferrer">{t.labPortal} ↗</a><p>Use your local agriculture office or a recognised soil testing laboratory to collect a sample. CropWise does not sell or endorse fertilizer products.</p></div></form><div className="panel results-panel"><h2><Leaf/> {t.recommend}</h2>{recommendations.length===0?<div className="empty-state"><Sprout size={38}/><p>{t.empty}</p></div>:<>{recommendations.map((r,i)=><div className="crop-result" key={r.name}><div className="rank">{i+1}</div><div className="crop-copy"><h3>{lang==="kn"?r.kn:r.name} <span>{r.season}</span></h3><p>{r.note}</p><small>{r.reason}</small></div><div className="match"><b>{r.match}%</b><span>range match</span></div></div>)}<button className="button secondary" onClick={()=>saveReport("Crop recommendation","recommendation",JSON.stringify({inputs:form,recommendations},null,2))}><Save size={16}/>{t.save}</button></>}</div></div></>,
 disease:<><div className="page-heading"><span className="eyebrow">IMAGE ASSISTED CHECK</span><h1>{t.diseaseTitle}</h1><p>{t.diseaseHint}</p></div><div className="two-col"><form className="panel" onSubmit={analyzeImage}><h2><Camera/> Leaf image</h2><div className="camera-actions"><button type="button" className="button secondary" onClick={openCamera}><Camera size={16}/> Open camera</button><button type="button" className="button secondary" onClick={()=>uploadRef.current?.click()}><Upload size={16}/> Choose photo</button><input ref={uploadRef} className="hidden-file" type="file" accept="image/*" onChange={e=>{setImage(e.target.files?.[0]||null);setDisease(null);setDiseaseError("")}} /></div>{cameraOpen&&<div className="camera-panel"><video ref={videoRef} autoPlay playsInline muted className="camera-video"/><canvas ref={canvasRef} className="hidden-file"/><button type="button" className="button primary" onClick={capturePhoto}><Camera size={16}/> Take photo</button><button type="button" className="button secondary" onClick={stopCamera}>Close camera</button></div>}{cameraError&&<div className="alert warning"><AlertTriangle/>{cameraError}</div>}{image&&<><p className="fine-print">Selected image: {image.name}</p><img className="preview" src={URL.createObjectURL(image)} alt="Selected leaf preview"/></>}<button className="button primary" disabled={!image}><Activity/>{t.analyzeImage}</button>{diseaseError&&<div className="alert error"><AlertTriangle/>{diseaseError}</div>}{disease&&<div className={`alert ${disease.status==="ok"?"success":"warning"}`}>{disease.status==="ok"?<CheckCircle2/>:<AlertTriangle/>}<div><b>{disease.diagnosis||"AI diagnosis not configured"}</b><p>{disease.message||"Model response received."}</p>{disease.confidence!=null&&<p>Confidence: {(disease.confidence*100).toFixed(1)}%</p>}{disease.cause&&<><b>Possible cause (preliminary)</b><p>{disease.cause}</p></>}{disease.prevention?.length>0&&<><b>{lang==="kn"?"ತಡೆಗಟ್ಟುವಿಕೆ":"Prevention"}</b><ul>{disease.prevention.map((item,i)=><li key={i}>{item}</li>)}</ul></>}{disease.treatment?.length>0&&<><b>Possible next steps / treatment guidance</b><ul>{disease.treatment.map((item,i)=><li key={i}>{item}</li>)}</ul></>}{disease.guidance?.length>0&&<><b>Additional guidance</b><ul>{disease.guidance.map((item,i)=><li key={i}>{item}</li>)}</ul></>}{disease.status==="ok"&&<button type="button" className="button secondary" onClick={()=>saveReport("Plant health check","disease",JSON.stringify({diagnosis:disease.diagnosis,confidence:disease.confidence,model:disease.model,cause:disease.cause,prevention:disease.prevention,treatment:disease.treatment,guidance:disease.guidance,imageName:image?.name,checkedAt:new Date().toISOString(),message:disease.message},null,2))}><Save size={15}/> Save diagnosis report</button>}</div></div>}</form><div className="panel"><h2><Activity/> Safe next steps</h2><ul className="advice-list"><li>Take a clear photo of both sides of the leaf.</li><li>Check whether symptoms are spreading and inspect nearby plants.</li><li>Avoid applying chemicals based only on an uncertain image result.</li><li>Confirm diagnosis with a local agriculture extension officer before treatment.</li></ul><p className="fine-print">No pesticide dose is recommended by this app.</p></div></div></>,
 market:<><div className="page-heading"><span className="eyebrow">OFFICIAL DATA INTEGRATION</span><h1>{t.marketTitle}</h1><p>{t.marketHint}</p></div><form className="panel market-form" onSubmit={searchMarket}><label>{t.commodity}<input value={marketForm.commodity} onChange={e=>setMarketForm({...marketForm,commodity:e.target.value})} placeholder="Tomato"/></label><label>{t.state}<input value={marketForm.state} onChange={e=>setMarketForm({...marketForm,state:e.target.value})} placeholder="Karnataka"/></label><label>{t.district}<input value={marketForm.district} onChange={e=>setMarketForm({...marketForm,district:e.target.value})} placeholder="Bijapur"/></label><button className="button primary"><Search/>{t.search}</button></form><div className="panel official-links"><b>{t.marketSources}</b><a href="https://www.remsl.in/" target="_blank" rel="noreferrer">{t.rems} ↗</a><a href="https://www.enam.gov.in/web/dashboard/agmarknet" target="_blank" rel="noreferrer">{t.enam} — choose state, district, APMC and commodity ↗</a><a href="https://karnataka.data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi" target="_blank" rel="noreferrer">{t.openData} ↗</a><p>These official links open the source website directly. Data freshness and market coverage vary; check the date and unit shown by the source.</p></div>{marketError&&<div className="alert warning"><AlertTriangle/><div><b>Market data unavailable</b><p>{marketError}</p></div></div>}{market&&<div className="panel"><h2>Market records ({market.count})</h2>{market.records?.length?<div className="table-wrap"><table><thead><tr>{Object.keys(market.records[0]).slice(0,8).map(k=><th key={k}>{k.replaceAll("_"," ")}</th>)}</tr></thead><tbody>{market.records.map((row,i)=><tr key={i}>{Object.keys(market.records[0]).slice(0,8).map(k=><td key={k}>{row[k]??"—"}</td>)}</tr>)}</tbody></table></div>:<p>No records returned for these filters. Try another commodity or district.</p>}<p className="fine-print">{market.note}</p><button className="button secondary" onClick={()=>saveReport(`Mandi price search: ${marketForm.commodity}`,"market",JSON.stringify({filters:marketForm,source:market.source,count:market.count,records:market.records,note:market.note,checkedAt:new Date().toISOString()},null,2))}><Save size={15}/> Save market report</button></div>}</>,
 library:<><div className="page-heading"><span className="eyebrow">FIELD REFERENCE</span><h1>{t.libraryTitle}</h1><p>General crop suitability ranges; local season and soil conditions matter.</p></div><div className="library-grid">{crops.map(c=><article className="panel crop-card" key={c.name}><div className="crop-emblem"><Sprout/></div><h3>{lang==="kn"?c.kn:c.name}</h3><span className="pill">{c.season}</span><div className="range-row"><span>Soil pH</span><b>{c.ph[0]}–{c.ph[1]}</b></div><div className="range-row"><span>Rainfall</span><b>{c.rain[0]}–{c.rain[1]} mm</b></div><div className="range-row"><span>Temperature</span><b>{c.temp[0]}–{c.temp[1]}°C</b></div><p>{c.note}</p></article>)}</div></>,
 reports:<><div className="page-heading"><span className="eyebrow">YOUR FARM NOTES</span><h1>{t.reportsTitle}</h1><p>Reports are stored locally in the backend SQLite database.</p></div>{reportError&&<div className="alert error">{reportError}</div>}{reports.length===0?<div className="panel empty-state"><Save size={38}/><p>{t.noReports}</p></div>:<div className="reports-list">{reports.map(r=><article className="panel report" key={r.id}><div><span className="pill">{r.kind}</span><h3>{r.title}</h3><small>{new Date(r.created_at).toLocaleString()}</small><ReportDetails details={r.details} lang={lang}/><div className="report-actions"><button className="button secondary" onClick={()=>{const w=window.open("","_blank","width=900,height=700");if(!w)return;w.document.write(printableReportHtml(r,lang));w.document.close()}}><Save size={15}/> {t.printPdf}</button></div></div><CheckCircle2/></article>)}</div>}</>
 }),[t,lang,backendError,loadingWeather,weather,current,weatherError,form,recommendations,busy,recommendError,image,disease,diseaseError,marketForm,market,marketError,crops,reports,reportError,voiceMessage,farms,activeFarmId,farmForm,farmError,farmMessage,farmBusy,editingFarmId]);
 if(!token)return(
  <div style={{minHeight:"100vh",display:"grid",placeItems:"center",background:"#f1f6f1",padding:20,boxSizing:"border-box"}}>
   <form onSubmit={submitAuth} style={{background:"#fff",padding:32,borderRadius:18,width:"100%",maxWidth:420,boxShadow:"0 10px 35px #0001",boxSizing:"border-box"}}>
    <h1 style={{color:"#17683f",margin:"0 0 8px"}}>CropWise</h1>
    <p style={{marginTop:0}}>{authMode==="login"?"Welcome back. Log in to continue.":"Create your farmer account."}</p>
    {authMode==="register"&&<input required placeholder="Full name" autoComplete="name" value={authForm.name} onChange={e=>setAuthForm({...authForm,name:e.target.value})} style={{width:"100%",padding:12,marginBottom:12,boxSizing:"border-box"}}/>}
    <input required type="email" placeholder="Email address" autoComplete="email" value={authForm.email} onChange={e=>setAuthForm({...authForm,email:e.target.value})} style={{width:"100%",padding:12,marginBottom:12,boxSizing:"border-box"}}/>
    <input required type="password" minLength={8} placeholder="Password (minimum 8 characters)" autoComplete={authMode==="login"?"current-password":"new-password"} value={authForm.password} onChange={e=>setAuthForm({...authForm,password:e.target.value})} style={{width:"100%",padding:12,marginBottom:12,boxSizing:"border-box"}}/>
    {authError&&<p role="alert" style={{color:authError.startsWith("Registration successful")?"#17683f":"#b42318"}}>{authError}</p>}
    <button type="submit" disabled={authBusy} style={{width:"100%",padding:13,background:"#17683f",color:"#fff",border:0,borderRadius:8,cursor:"pointer"}}>{authBusy?"Please wait...":authMode==="login"?"Log in":"Create account"}</button>
    <p style={{textAlign:"center",marginTop:18}}>{authMode==="login"?"New farmer? ":"Already registered? "}
     <button type="button" onClick={()=>{setAuthMode(authMode==="login"?"register":"login");setAuthError("")}} style={{border:0,background:"none",color:"#17683f",cursor:"pointer",fontWeight:"bold"}}>{authMode==="login"?"Register":"Log in"}</button>
    </p>
   </form>
  </div>
 );

 return <div className="app-shell"><aside className="sidebar"><div className="brand"><div className="brand-mark"><Sprout/></div><div><b>CropWise</b><span>SMART AGRICULTURE</span></div><button className="mobile-close" onClick={()=>document.body.classList.remove("nav-open")}><X/></button></div><div className="nav-label">WORKSPACE</div><nav>{nav.map(([id,label,Icon])=><button key={id} className={`nav-item ${page===id?"active":""}`} onClick={()=>{setPage(id);document.body.classList.remove("nav-open")}}><Icon size={19}/><span>{t[id]||label}</span>{id==="reports"&&reports.length>0&&<i>{reports.length}</i>}{id==="farms"&&farms.length>0&&<i>{farms.length}</i>}</button>)}</nav><div className="sidebar-bottom"><div className="side-tip"><Leaf/><b>Grow with confidence</b><p>Use measured soil values and confirm important decisions locally.</p></div><small>CropWise · Local build</small></div></aside>
 <main className="main"><header className="topbar"><button className="mobile-menu" onClick={()=>document.body.classList.add("nav-open")}><Menu/></button><div className="crumb">Workspace <span>/</span> {t[page]||page}</div><div className="top-actions"><button className="language-button" onClick={()=>setLang(lang==="en"?"kn":"en")}><Languages size={17}/>{t.language}</button><button className="language-button" onClick={logout} title="Log out">Log out</button><div className="avatar">CW</div></div></header><div className="page-content">{content[page]}</div><footer>CropWise · Practical agriculture guidance <span>•</span> Not a substitute for local expert advice</footer></main>
 <section className="voice-widget"><div className="voice-head"><div className="voice-icon"><Mic size={18}/></div><div><b>{t.assistant}</b><small>{t.assistantHint}</small></div><button className="icon-button" onClick={()=>speak(voiceMessage||t.assistantReady)} title="Read response"><Volume2 size={16}/></button></div><div className="voice-body">{voiceText&&<p className="heard">“{voiceText}”</p>}{voiceMessage&&<p>{voiceMessage}</p>}<button className="button voice-button" onClick={startVoice} disabled={listening}>{listening?<><MicOff/>{t.listening}</>:<><Mic/>{t.speak}</>}</button></div></section>
 </div>
}
createRoot(document.getElementById("root")).render(<React.StrictMode><App/></React.StrictMode>);
