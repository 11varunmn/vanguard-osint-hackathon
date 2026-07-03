import { useEffect, useState } from "react"



export default function ReportView(){


const [report,setReport]=useState<any>(null)





useEffect(()=>{


const activeCase =
JSON.parse(
localStorage.getItem("active_case")!
)


fetch(

`http://127.0.0.1:8000/api/v1/report?case_id=${activeCase.id}`

)

.then(res=>res.json())

.then(data=>{

setReport(data)

})


},[])








const printReport = () => {


if(!report)
return




const html = `

<h1>VANGUARD OSINT FORENSIC REPORT</h1>

<hr/>


<h2>${report.case.case_number}</h2>


<p>
<b>Title:</b>
${report.case.title}
</p>


<p>
<b>Classification:</b>
${report.case.classification}
</p>



<h3>Executive Summary</h3>


<p>
${report.summary}
</p>



<h3>Extracted Intelligence</h3>



<p>

<b>Accounts:</b>

<br/>

${
report.entities.accounts.join(", ")
||
"No accounts found"
}

</p>




<p>

<b>Hashtags:</b>

<br/>

${
report.entities.hashtags.join(", ")
||
"No hashtags found"
}

</p>





<h3>Evidence Vault</h3>



${

report.evidence.map((ev:any)=>

`

<p>

<b>${ev.filename}</b>

<br/>

SHA-256:

<br/>

${ev.hash}


</p>


`

).join("")


}




<hr/>


<h3>

✓ ${report.integrity}

</h3>


`




const win =
window.open("", "_blank")



if(win){


win.document.open()


win.document.write(html)


win.document.close()




setTimeout(()=>{


win.focus()


win.print()


},500)


}



}









if(!report){


return(

<div className="p-5 text-accent font-mono">

Loading Report...

</div>

)


}










return(

<div className="
flex-1
overflow-y-auto
p-5
space-y-4
">







<div className="
bg-panel
border border-border
rounded-xl
p-6
">



<div className="
font-mono
text-[10px]
text-accent
">

VANGUARD OSINT FORENSIC REPORT

</div>




<h1 className="text-2xl font-bold mt-4">

{report.case.case_number}

</h1>




<div className="text-sm mt-2">

{report.case.title}

</div>




<div className="
font-mono
text-xs
text-muted
mt-4
">

Classification:


<span className="text-danger">

{" "}
{report.case.classification}

</span>


</div>



</div>










<div className="
bg-panel
border border-border
rounded-lg
p-5
">


<div className="
font-mono
text-xs
text-muted
mb-3
">

EXECUTIVE SUMMARY

</div>



<p className="text-xs">

{report.summary}

</p>


</div>










<div className="
bg-panel
border border-border
rounded-lg
p-5
">


<div className="
font-mono
text-xs
text-muted
mb-3
">

EXTRACTED INTELLIGENCE

</div>



<div className="text-xs">


Accounts:


<div className="text-accent mt-2">


{
report.entities.accounts.join(", ")
||
"No accounts found"
}


</div>



<br/>



Hashtags:



<div className="text-accent mt-2">


{
report.entities.hashtags.join(", ")
||
"No hashtags found"
}


</div>



</div>


</div>









<div className="
bg-panel
border border-border
rounded-lg
p-5
">


<div className="
font-mono
text-xs
text-muted
mb-3
">

EVIDENCE VAULT

</div>





{


report.evidence.map(
(ev:any,i:number)=>(


<div

key={i}

className="
bg-bg3
rounded
p-3
mb-3
"

>


<div className="text-accent">

{ev.filename}

</div>



<div className="
font-mono
text-[10px]
break-all
">

SHA-256:

{ev.hash}


</div>



</div>


)

)


}



</div>










<div className="
bg-panel
border border-border
rounded-lg
p-5
text-accent
font-mono
text-xs
">


✓ {report.integrity}


</div>









<button

onClick={printReport}

className="
w-full
py-3
border border-accent
text-accent
rounded
font-bold
hover:bg-accent/10
"

>


EXPORT REPORT ↓


</button>





</div>


)


}