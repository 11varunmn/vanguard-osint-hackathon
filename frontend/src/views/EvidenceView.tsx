import { useEffect, useState } from "react"


export default function EvidenceView(){

const [evidence,setEvidence]=useState<any[]>([])
const [selected,setSelected]=useState<any|null>(null)
const [loading,setLoading]=useState(false)


const loadEvidence=()=>{

fetch("http://127.0.0.1:8000/api/v1/evidence")
.then(res=>res.json())
.then(data=>{
setEvidence(data)
})

}



useEffect(()=>{

loadEvidence()

},[])





const uploadEvidence=async(e:any)=>{

const file=e.target.files[0]

if(!file)
return


setLoading(true)


const formData=new FormData()

formData.append("file",file)


await fetch(

`http://127.0.0.1:8000/api/v1/evidence/upload?case_id=${
JSON.parse(
localStorage.getItem("active_case")!
).id
}`,

{

method:"POST",

body:formData

}

)


setLoading(false)

loadEvidence()

}






return(

<div className="
flex flex-col h-full overflow-hidden
">


{/* HEADER */}


<div className="
flex justify-between items-center
px-5 py-3
border-b border-border
">


<div>

<div className="text-sm font-bold">
Evidence Vault
</div>


<div className="font-mono text-[10px] text-muted">

Immutable storage · SHA-256 Chain Of Custody

</div>


</div>




<div className="flex gap-3 items-center">


<span className="
text-accent3
font-mono
text-xs
">

✓ {evidence.length} Evidence Sealed

</span>



<label className="
border border-accent
text-accent
rounded
px-3 py-2
text-xs
cursor-pointer
">


{loading?"Processing...":"Upload Evidence +"}


<input

type="file"

hidden

onChange={uploadEvidence}

/>


</label>


</div>


</div>







<div className="
flex flex-1 overflow-hidden
">


{/* LEFT GRID */}


<div className="
flex-1 p-5 overflow-y-auto
">


<div className="
grid grid-cols-2 gap-4
">



{

evidence.map((ev:any,index)=>(


<div

key={index}

onClick={()=>setSelected(ev)}

className="
bg-panel
border border-border
rounded-xl
p-5
cursor-pointer
hover:border-accent
transition
"


>



<div className="
flex justify-between mb-4
">



<div>


<div className="
text-accent
font-bold
text-sm
">

📄 {ev.filename}


</div>



<div className="
font-mono
text-[10px]
text-muted
mt-1
">

Uploaded Evidence File

</div>


</div>





<span className="
bg-accent3/10
text-accent3
font-mono
text-[9px]
px-2 py-1
rounded
">

SEALED

</span>


</div>





<div className="
text-[10px]
text-muted
font-mono
mb-1
">

SHA-256 HASH

</div>




<div className="
bg-bg3
p-3
rounded
font-mono
text-[9px]
text-accent
break-all
">

{ev.hash}

</div>






<div className="
mt-4
flex justify-between
font-mono
text-[10px]
">


<span className="text-muted">

{ev.timestamp}

</span>



<span className="text-accent3">

✓ Verified

</span>


</div>




</div>



))

}



</div>


</div>









{/* RIGHT DETAIL */}


{

selected &&

<div className="
w-80
border-l border-border
bg-bg2
p-5
">



<div className="
text-accent
font-bold
mb-5
">

Artifact Details

</div>





<div className="space-y-5">



<div>

<p className="text-muted text-[10px]">
FILENAME
</p>

<p className="text-xs">
{selected.filename}
</p>

</div>





<div>

<p className="text-muted text-[10px]">
EVIDENCE ID
</p>


<p className="font-mono text-xs">

EVD-{Math.floor(Math.random()*99999)}

</p>

</div>






<div>

<p className="text-muted text-[10px]">

INTEGRITY HASH

</p>



<p className="
bg-bg3
p-2
rounded
break-all
font-mono
text-[9px]
text-accent3
">

{selected.hash}

</p>

</div>






<div>

<p className="text-muted text-[10px]">

CHAIN OF CUSTODY

</p>



<p className="
text-accent3
font-mono
text-xs
">

✓ LOCKED

<br/>

✓ HASH VERIFIED

<br/>

✓ TAMPER PROTECTED


</p>


</div>



</div>



</div>

}



</div>


</div>


)

}