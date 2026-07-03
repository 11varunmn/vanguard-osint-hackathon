import { useState, useEffect, ReactNode } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import NewCaseModal from './NewCaseModal'


interface LayoutProps {
  children: ReactNode
  onLogout: () => void
}


const NAV = [

  { path:'/dashboard',icon:'⬡',label:'Dashboard',badge:'3',badgeColor:'text-accent' },

  { path:'/stylometry',icon:'≋',label:'Stylometry',badge:'87%',badgeColor:'text-accent3' },

  { path:'/graph',icon:'◈',label:'Graph Explorer',badge:null,badgeColor:'' },

  { path:'/evidence',icon:'◎',label:'Evidence Vault',badge:'12',badgeColor:'text-accent' },

  { path:'/report',icon:'▦',label:'Reports',badge:null,badgeColor:'' },

]



export default function Layout({children,onLogout}:LayoutProps){


const location=useLocation()

const navigate=useNavigate()


const active=location.pathname


const [showNewCase,setShowNewCase]=useState(false)


const [cases,setCases]=useState<any[]>([])




useEffect(()=>{


fetch("http://127.0.0.1:8000/api/v1/cases")


.then(res=>res.json())


.then(data=>{


setCases(data)


})


},[])






return (

<div
style={{
display:'grid',
gridTemplateRows:'52px 1fr',
gridTemplateColumns:'220px 1fr 290px',
height:'100vh'
}}
>



{/* TOP BAR */}


<div
style={{gridColumn:'1/-1'}}
className="
flex items-center gap-0
border-b border-border
bg-bg2 px-5
"
>



<div className="flex items-center gap-2 mr-8">


<div>


<div className="
font-extrabold
text-accent
tracking-widest
uppercase
text-sm
">

VANGUARD

</div>


<div className="
font-mono
text-muted
text-[9px]
tracking-widest
">

OSINT PLATFORM v0.9

</div>


</div>


</div>





{/* NAV */}


<div className="flex flex-1">


{NAV.map(n=>(


<button

key={n.path}

onClick={()=>navigate(n.path)}

className={`
flex items-center gap-2
px-4 h-[52px]
text-xs
uppercase
tracking-widest
border-b-2

${active===n.path

?'text-accent border-accent'

:'text-muted border-transparent'}

`}

>


{n.icon}

{n.label}


</button>


))}


</div>






<div className="flex items-center gap-3">


<span className="
font-mono
text-accent
text-xs
">

LIVE

</span>




<button

onClick={()=>setShowNewCase(true)}

className="
border border-accent
text-accent
px-3 py-1
rounded
text-xs
"

>

+ New Case

</button>





<button

onClick={onLogout}

className="
border border-border
px-3 py-1
rounded
text-xs
"

>

Logout

</button>



</div>


</div>







{/* LEFT SIDEBAR */}


<div className="
bg-bg2
border-r border-border
overflow-y-auto
py-4
">



<div className="
font-mono
text-muted
text-[9px]
uppercase
px-4 mb-2
">

Workspace

</div>




{NAV.map(n=>(


<button

key={n.path}

onClick={()=>navigate(n.path)}

className="
w-full flex gap-2
px-4 py-2
text-xs
text-muted
"

>

<span>{n.icon}</span>

{n.label}

</button>


))}






{/* SUBJECTS */}



<div className="
font-mono
text-muted
text-[9px]
uppercase
px-4 mt-6 mb-2
">

Subjects

</div>




{

[


...cases.map(c=>({

init:c.username
.replace("@","")
.substring(0,2)
.toUpperCase(),

name:c.username,

plat:c.platform,

score:"NEW",

color:"#00d4ff"

})),



{
init:'AX',
name:'@anon_x7',
plat:'Twitter · Reddit',
score:'0.87',
color:'#ef4444'
},


{
init:'DB',
name:'darkbyte_99',
plat:'Discord',
score:'0.61',
color:'#7c3aed'
}


].map(s=>(


<div

key={s.name}

className="
flex items-center
gap-2 mx-2
px-2 py-2
rounded
"

>


<div

className="
w-7 h-7
rounded-full
flex items-center justify-center
text-xs
"

style={{
background:s.color+'22',
color:s.color
}}

>

{s.init}

</div>



<div className="flex-1">


<div className="text-xs">

{s.name}

</div>


<div className="
font-mono
text-[10px]
text-muted
">

{s.plat}

</div>


</div>




<div
className="text-xs"
style={{color:s.color}}
>

{s.score}

</div>



</div>


))

}



</div>
{/* MAIN CONTENT */}


<div className="
overflow-hidden
flex flex-col
bg-bg
">

{children}

</div>






{/* RIGHT PANEL */}


<RightPanel />







{/* NEW CASE MODAL */}


{showNewCase && (


<NewCaseModal


onClose={()=>setShowNewCase(false)}



onCreated={(caseData)=>{


setCases(prev=>[

caseData,

...prev

])


}}


/>


)}




</div>


)

}









function RightPanel(){


const [auditLog]=useState([


{
color:'#00d4ff',
time:'LIVE',
msg:'SYSTEM ONLINE'
},


{
color:'#10b981',
time:'READY',
msg:'DATABASE CONNECTED'
},


{
color:'#7c3aed',
time:'WAIT',
msg:'AWAITING ANALYSIS'
}


])





return (


<div className="
bg-bg2
border-l border-border
overflow-y-auto
p-4
">





<div className="
font-mono
text-[9px]
uppercase
tracking-widest
text-muted
mb-3
">

Live Audit Log

</div>






<div className="space-y-2">



{auditLog.map((a,i)=>(


<div

key={i}

className="
flex gap-2
font-mono
text-[10px]
"

>


<span

className="
w-2 h-2
rounded-full
mt-1
"

style={{
background:a.color
}}

/>



<span className="text-muted">

{a.time}

</span>



<span>

{a.msg}

</span>




</div>


))}



</div>









<div className="
mt-8
font-mono
text-[9px]
uppercase
tracking-widest
text-muted
mb-3
">

Selected Entity

</div>





<div className="
bg-panel
border border-border
rounded-lg
p-3
">



<div className="
text-sm
font-bold
text-accent
">

Investigation Ready

</div>




<div className="
font-mono
text-[10px]
text-muted
mt-2
">

Create a case to begin SOCMINT analysis.

</div>



</div>





</div>


)

}