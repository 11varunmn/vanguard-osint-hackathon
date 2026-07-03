import { useEffect, useRef, useState } from "react"


type NodeType={
id:string
label:string
type:string
x:number
y:number
color:string
}


type EdgeType={
source:string
target:string
label:string
}




export default function GraphView(){


const canvasRef=useRef<HTMLCanvasElement>(null)


const [nodes,setNodes]=useState<NodeType[]>([])

const [edges,setEdges]=useState<EdgeType[]>([])






useEffect(()=>{


fetch(
"http://127.0.0.1:8000/api/v1/evidence"
)

.then(res=>res.json())

.then(data=>{
console.log(
"GRAPH DATA",
data
)
const activeCase =
JSON.parse(
localStorage.getItem("active_case")!
)


data =
data.filter(
(ev:any)=>
ev.case_id===activeCase.id
)

let tempNodes:NodeType[]=[]

let tempEdges:EdgeType[]=[]




data.forEach(
(ev:any,index:number)=>{


const evidenceId=
"evidence_"+index




// evidence node


tempNodes.push({

id:evidenceId,

label:
ev.filename || ev.name || "Evidence File",
type:"Evidence",

x:0.5,

y:0.2,

color:"#00d4ff"

})






if(
ev.analysis &&
(
ev.analysis.mentions ||
ev.analysis.hashtags
)
){


// mentions

const mentions =
Array.isArray(ev.analysis.mentions)
? ev.analysis.mentions
: [ev.analysis.mentions]


mentions.forEach(
(m:string,i:number)=>{


if(!m)
return


const id=
"mention_"+m


tempNodes.push({

id:id,

label:m,

type:"Account",

x:0.25+(i*0.2),

y:0.6,

color:"#ef4444"

})


tempEdges.push({

source:evidenceId,

target:id,

label:"mentions"

})


})







// hashtags

const hashtags =
Array.isArray(ev.analysis.hashtags)
? ev.analysis.hashtags
: [ev.analysis.hashtags]


hashtags.forEach(
(h:string,i:number)=>{


if(!h)
return


const id=
"tag_"+h


tempNodes.push({

id:id,

label:h,

type:"Hashtag",

x:0.55+(i*0.15),

y:0.75,

color:"#f59e0b"

})


tempEdges.push({

source:evidenceId,

target:id,

label:"uses"

})


})



}



})


setNodes(tempNodes)

setEdges(tempEdges)


})


},[])
useEffect(()=>{


const canvas=canvasRef.current


if(!canvas)
return


const ctx=canvas.getContext("2d")!



const resize=()=>{

canvas.width=canvas.offsetWidth

canvas.height=canvas.offsetHeight

}


resize()


window.addEventListener(
"resize",
resize
)




const draw=()=>{


ctx.clearRect(
0,
0,
canvas.width,
canvas.height
)




const pos=(n:NodeType)=>({

x:n.x*canvas.width,

y:n.y*canvas.height

})





// draw edges


edges.forEach(e=>{


const a=nodes.find(
n=>n.id===e.source
)


const b=nodes.find(
n=>n.id===e.target
)


if(!a||!b)
return


const pa=pos(a)

const pb=pos(b)



ctx.beginPath()


ctx.moveTo(
pa.x,
pa.y
)


ctx.lineTo(
pb.x,
pb.y
)


ctx.strokeStyle=
"rgba(0,212,255,.5)"


ctx.lineWidth=2


ctx.stroke()






ctx.fillStyle="#00d4ff"

ctx.font="10px monospace"


ctx.fillText(

e.label,

(pa.x+pb.x)/2,

(pa.y+pb.y)/2

)


})







// draw nodes


nodes.forEach(n=>{


const p=pos(n)



ctx.beginPath()


ctx.arc(
p.x,
p.y,
22,
0,
Math.PI*2
)



ctx.fillStyle=n.color+"33"

ctx.strokeStyle=n.color

ctx.lineWidth=2


ctx.fill()

ctx.stroke()





ctx.fillStyle="#e2e8f0"

ctx.font="12px monospace"

ctx.textAlign="center"



ctx.fillText(

n.label,

p.x,

p.y+40

)



})



requestAnimationFrame(draw)


}



draw()



return()=>{

window.removeEventListener(
"resize",
resize
)

}


},[nodes,edges])








return(

<div className="
relative
flex-1
overflow-hidden
">



<canvas

ref={canvasRef}

className="
w-full h-full
"

/>





<div className="
absolute
top-4 left-4
bg-bg/90
border border-border
rounded
p-3
">



<div className="
font-mono
text-[10px]
text-muted
">

SOCMINT LINK GRAPH

</div>



<div className="
font-mono
text-xs
text-accent
">

{nodes.length} nodes · {edges.length} links


</div>



</div>




</div>


)

}