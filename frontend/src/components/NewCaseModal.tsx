import { useState } from "react"


export default function NewCaseModal({
  onClose,
  onCreated
}:{
  onClose:()=>void
  onCreated:(c:any)=>void
}){


const [title,setTitle]=useState("")
const [username,setUsername]=useState("")
const [platform,setPlatform]=useState("Twitter")
const [classification,setClassification]=useState("RESTRICTED")


const createCase = async () => {


const res = await fetch(
"http://127.0.0.1:8000/api/v1/cases",
{

method:"POST",

headers:{
"Content-Type":"application/json"
},

body:JSON.stringify({

title:title,

username:username,

platform:platform,

classification:classification

})

}

)


const data = await res.json()


console.log(
"CASE CREATED",
data
)


localStorage.setItem(
"active_case",
JSON.stringify(data)
)


onCreated(data)


onClose()


}






return (

<div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50">


<div className="w-[460px] bg-panel border border-accent/30 rounded-xl p-6">


<h2 className="text-lg font-bold mb-2">
Create New Case
</h2>


<p className="text-xs text-muted mb-6">
All data will be evidence-sealed from creation.
</p>




{/* username */}

<label className="font-mono text-[10px]">
SUSPECT USERNAME / HANDLE
</label>


<input

value={username}

onChange={(e)=>setUsername(e.target.value)}

placeholder="@example_user"

className="
w-full mt-2 mb-4
bg-bg3 border border-border
rounded-md px-3 py-2
font-mono text-xs
"

/>





{/* platform */}


<label className="font-mono text-[10px]">
SOURCE PLATFORM
</label>


<select

value={platform}

onChange={(e)=>setPlatform(e.target.value)}

className="
w-full mt-2 mb-4
bg-bg3 border border-border
rounded-md px-3 py-2
font-mono text-xs
"

>


<option>Twitter</option>

<option>Reddit</option>

<option>Telegram</option>

<option>Discord</option>

<option>Instagram</option>


</select>





<label className="font-mono text-[10px]">
CASE TITLE
</label>


<input

value={title}

onChange={(e)=>setTitle(e.target.value)}

placeholder="Operation Ghost Trace"

className="
w-full mt-2 mb-4
bg-bg3 border border-border
rounded-md px-3 py-2
font-mono text-xs
"

/>





<label className="font-mono text-[10px]">
CLASSIFICATION
</label>



<select

value={classification}

onChange={(e)=>setClassification(e.target.value)}

className="
w-full mt-2 mb-6
bg-bg3 border border-border
rounded-md px-3 py-2
font-mono text-xs
"

>


<option>RESTRICTED</option>

<option>CONFIDENTIAL</option>

<option>PUBLIC</option>


</select>






<div className="flex justify-end gap-3">


<button

onClick={onClose}

className="
px-4 py-2
border border-border
rounded-md text-xs
"

>

Cancel

</button>



<button

onClick={createCase}

className="
px-4 py-2
border border-accent
text-accent
rounded-md text-xs
"

>

Create Case ▸

</button>


</div>



</div>


</div>


)

}