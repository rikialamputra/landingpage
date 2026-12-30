const $ = id => document.getElementById(id);
function toast(message){const el=$("toast");el.textContent=message;el.classList.add("show");clearTimeout(window.__toastTimer);window.__toastTimer=setTimeout(()=>el.classList.remove("show"),2600);}
const renewForm=$("renewForm");
const renewValue=id=>$(id).value.trim();
const validPort=value=>/^\d+$/.test(value)&&Number(value)>=1&&Number(value)<=65535;
renewForm.addEventListener("submit",event=>{
  event.preventDefault();
  const username=renewValue("renewUsername");
  const remoteIp=renewValue("renewRemoteIp");
  const api=renewValue("renewApiPort");
  const winbox=renewValue("renewWinboxPort");
  const extra=renewValue("renewExtraPort");
  const extraTarget=renewValue("renewExtraTargetPort");
  if(!/^[a-zA-Z0-9_-]{3,32}$/.test(username))return toast("Username harus 3–32 karakter: huruf, angka, _ atau -.");
  const octets=remoteIp.split(".");
  if(octets.length!==4||octets.some(part=>!/^\d{1,3}$/.test(part)||Number(part)>255))return toast("Remote IP tidak valid.");
  if(![api,winbox].every(validPort)||(extra&&!validPort(extra))||(extraTarget&&!validPort(extraTarget)))return toast("Semua port yang diisi harus bernilai 1–65535.");
  if(Boolean(extra)!==Boolean(extraTarget))return toast("Isi Port tambahan (public) dan Port tujuan secara bersamaan.");
  const ports=[Number(api),Number(winbox),...(extra?[Number(extra)]:[])];
  if(new Set(ports).size!==ports.length)return toast("Port API, Winbox, dan tambahan tidak boleh sama.");
  const lines=[
    `/ip firewall nat add chain=dstnat dst-address=103.112.162.253 protocol=tcp dst-port=${api} action=dst-nat to-addresses=${remoteIp} to-ports=8728 comment="${username}| API"`,
    `/ip firewall nat add chain=dstnat dst-address=103.112.162.253 protocol=tcp dst-port=${winbox} action=dst-nat to-addresses=${remoteIp} to-ports=8291 comment="${username}| Winbox"`
  ];
  if(extra)lines.push(`/ip firewall nat add chain=dstnat dst-address=103.112.162.253 protocol=tcp dst-port=${extra} action=dst-nat to-addresses=${remoteIp} to-ports=${extraTarget} comment="${username}| Additional port ${extra} to ${extraTarget}"`);
  $("renewCode").textContent=lines.join("\n");
  $("renewOutput").classList.remove("hidden");
  $("renewOutput").scrollIntoView({behavior:"smooth",block:"nearest"});
  toast("Konfigurasi NAT berhasil dibuat.");
});
renewForm.addEventListener("reset",()=> $("renewOutput").classList.add("hidden"));
$("renewCopy").addEventListener("click",async()=>{
  try{await navigator.clipboard.writeText($("renewCode").textContent);toast("Konfigurasi NAT disalin.");}
  catch{toast("Clipboard tidak tersedia di browser ini.");}
});
function applyTheme(theme){document.body.dataset.theme=theme;const light=theme==="light";$("themeIcon").textContent=light?"☾":"☀";$("themeLabel").textContent=light?"Dark mode":"Light mode";}
applyTheme(localStorage.getItem("alamhost-admin-theme")||"dark");
$("themeToggle").addEventListener("click",()=>{const next=document.body.dataset.theme==="light"?"dark":"light";applyTheme(next);localStorage.setItem("alamhost-admin-theme",next);});
