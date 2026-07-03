import { useEffect, useState } from "react"


type Result = {

score:number

features:{
name:string
val:number
}[]

signals:string[]

}




export default function StylometryView(){


const [result,setResult]=useState<Result|null>(null)

const [loading,setLoading]=useState(false)





const analyze = async()=>{


setLoading(true)


const activeCase =
JSON.parse(
localStorage.getItem("active_case")!
)



const res = await fetch(

`http://127.0.0.1:8000/api/v1/stylometry?case_id=${activeCase.id}`

)



const data =
await res.json()



setResult(data)


setLoading(false)


}





useEffect(()=>{


analyze()


},[])






const color=(score:number)=>{


if(score>=80)
return "#ef4444"


if(score>=60)
return "#f59e0b"


return "#10b981"

}






return(

<div className="
flex flex-col
h-full
overflow-hidden
">



<div className="
flex justify-between
items-center
px-5 py-3
border-b border-border
">


<div>


<div className="
font-bold
text-sm
">

Linguistic Stylometry Engine

</div>



<div className="
font-mono
text-[10px]
text-muted
">

Evidence based authorship similarity analysis

</div>


</div>




<button

onClick={analyze}

className="
border border-accent
text-accent
px-4 py-2
rounded
text-xs
"

>


{loading?"Analyzing...":"Refresh Analysis ▸"}


</button>



</div>






<div className="
flex-1
overflow-y-auto
p-5
">



{
result && (


<div className="space-y-4">



<div className="
bg-panel
border border-border
rounded-xl
p-6
flex gap-6
">



<div className="
w-28 h-28
rounded-full
border border-border
flex flex-col
items-center
justify-center
">


<div

className="
text-4xl
font-bold
"

style={{
color:
color(
Math.round(result.score*100)
)
}}

>


{Math.round(result.score*100)}%


</div>


<div className="
font-mono
text-[10px]
text-muted
">

MATCH

</div>


</div>





<div>


<div className="
text-xl
font-bold
">

Authorship Similarity

</div>


<div className="
font-mono
text-xs
text-muted
mt-3
">

Writing fingerprint comparison completed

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
text-[10px]
uppercase
text-muted
mb-3
">

Feature Analysis

</div>



{


result.features.map((f,i)=>(


<div

key={i}

className="
font-mono
text-xs
text-accent
mb-2
"

>

✓ {f.name} : {Math.round(f.val*100)}%

</div>


))


}


</div>








<div className="
bg-panel
border border-border
rounded-lg
p-5
">


<div className="
font-mono
text-[10px]
uppercase
text-muted
mb-3
">

Detected Signals

</div>


{


result.signals.map((s,i)=>(


<div

key={i}

className="
font-mono
text-xs
text-accent
mb-2
"

>

✓ {s}

</div>


))


}


</div>





</div>


)
}



</div>



</div>

)

}