import { useState } from 'react'


export default function LoginPage({onLogin}:{onLogin:(t:string)=>void}) {


  const [email,setEmail] = useState("")
  const [password,setPassword] = useState("")
  const [error,setError] = useState("")
  const [loading,setLoading] = useState(false)



  const login = async () => {

    setError("")
    setLoading(true)


    const res = await fetch(
      "http://127.0.0.1:8000/auth/login",
      {
        method:"POST",
        headers:{
          "Content-Type":"application/json"
        },
        body:JSON.stringify({
          email,
          password
        })
      }
    )


    setLoading(false)


    if(!res.ok){

      setError("ACCESS DENIED · INVALID ANALYST KEY")
      return

    }


    const data = await res.json()

    localStorage.setItem(
      "vanguard_token",
      data.access_token
    )

    onLogin(data.access_token)

  }





  return (

    <div className="min-h-screen bg-bg flex items-center justify-center relative overflow-hidden">



      {/* background grid */}

      <div className="absolute inset-0 opacity-20"
        style={{
          backgroundImage:
          "linear-gradient(#00d4ff22 1px, transparent 1px),linear-gradient(90deg,#00d4ff22 1px,transparent 1px)",
          backgroundSize:"40px 40px"
        }}
      />



      <div className="relative w-[430px] bg-panel/90 border border-accent/30 rounded-2xl shadow-2xl overflow-hidden">


        {/* top glow */}

        <div className="h-1 bg-accent"/>



        <div className="p-8">



          {/* Logo */}

          <div className="text-center mb-10">


            <div className="mx-auto mb-5 w-16 h-16 border-2 border-accent rounded-xl flex items-center justify-center text-accent text-3xl">

              ◈

            </div>


            <h1 className="text-3xl font-black tracking-widest text-accent">

              VANGUARD

            </h1>


            <p className="font-mono text-[10px] text-muted mt-2">

              OSINT PLATFORM v0.9

            </p>


            <p className="font-mono text-[10px] text-danger mt-1">

              RESTRICTED ACCESS

            </p>



          </div>







          {/* form */}


          <div className="space-y-5">



            <div>


              <label className="font-mono text-[10px] text-muted">

                ANALYST EMAIL

              </label>


              <input

                value={email}

                onChange={e=>setEmail(e.target.value)}

                className="
                mt-2 w-full bg-bg3 
                border border-border 
                rounded-md px-4 py-3
                font-mono text-sm
                outline-none
                focus:border-accent
                "

              />


            </div>





            <div>


              <label className="font-mono text-[10px] text-muted">

                ACCESS PASSPHRASE

              </label>


              <input

                type="password"

                value={password}

                onChange={e=>setPassword(e.target.value)}

                className="
                mt-2 w-full bg-bg3
                border border-border
                rounded-md px-4 py-3
                font-mono text-sm
                outline-none
                focus:border-accent
                "

              />


            </div>






            {error &&

              <div className="border border-danger/40 bg-danger/10 rounded p-2 text-danger font-mono text-xs">

                ⚠ {error}

              </div>

            }







            <button

              onClick={login}

              disabled={loading}

              className="
              w-full py-3
              border border-accent
              bg-accent/10
              text-accent
              rounded-md
              font-bold
              tracking-widest
              hover:bg-accent/20
              transition
              "

            >


              {loading
                ? "VERIFYING..."
                : "ACCESS PLATFORM ▸"
              }


            </button>




          </div>








          <div className="mt-8 text-center font-mono text-[10px] text-muted">


            Authorized analysts only

            <br/>

            All sessions are logged & audited


          </div>




        </div>



      </div>



    </div>

  )

}