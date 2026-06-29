import React, {useEffect, useState} from 'react'

function authHeaders(){
  const token = localStorage.getItem('token')
  if(token) return { 'Authorization': 'Bearer ' + token, 'Content-Type':'application/json' }
  return { 'Content-Type':'application/json' }
}

function TournamentView({tournament, back}){
  const [teams,setTeams]=useState([])
  const [matches,setMatches]=useState([])
  const [standings,setStandings]=useState([])

  function load(){
    fetch('/api/tournaments/'+tournament.id+'/teams').then(r=>r.json()).then(setTeams)
    fetch('/api/tournaments/'+tournament.id+'/matches').then(r=>r.json()).then(setMatches)
    fetch('/api/tournaments/'+tournament.id+'/standings').then(r=>r.json()).then(setStandings)
  }

  useEffect(()=>{load()},[tournament])

  async function addTeam(e){
    e.preventDefault()
    const name = e.target.name.value
    await fetch('/api/tournaments/'+tournament.id+'/teams', {method:'POST', headers:authHeaders(), body: JSON.stringify({name})})
    load()
  }

  async function genFixtures(){
    await fetch('/api/tournaments/'+tournament.id+'/generate_fixtures', {method:'POST', headers:authHeaders()})
    load()
  }

  async function setScore(e,m){
    e.preventDefault()
    const home = e.target.home.value
    const away = e.target.away.value
    await fetch('/api/matches/'+m.id+'/score', {method:'POST', headers:authHeaders(), body: JSON.stringify({home_score:home, away_score:away})})
    load()
  }

  return (
    <div>
      <button onClick={back}>← Tornei</button>
      <h2>{tournament.name}</h2>
      <h3>Squadre</h3>
      <form onSubmit={addTeam}><input name="name" required/><button>Aggiungi</button></form>
      <ul>{teams.map(t=> <li key={t.id}>{t.name}</li>)}</ul>
      <h3>Partite</h3>
      <button onClick={genFixtures}>Genera fixture</button>
      <ul>{matches.map(m=> <li key={m.id}>{(m.date||'')+' '+m.home_team+' '+(m.home_score||0)+':'+(m.away_score||0)+' '+m.away_team}
        <form onSubmit={(e)=>setScore(e,m)} style={{display:'inline'}}>
          <input name="home" size="1" defaultValue={m.home_score||0}/>
          <input name="away" size="1" defaultValue={m.away_score||0}/>
          <button>Aggiorna</button>
        </form>
      </li>)}</ul>
      <h3>Classifica</h3>
      <ol>{standings.map(s=> <li key={s.team_id}>{s.name} — {s.points} pts</li>)}</ol>
    </div>
  )
}

export default function App(){
  const [tournaments, setT] = useState([])
  const [selected, setSelected] = useState(null)
  const [user, setUser] = useState(null)

  function load(){
    fetch('/api/tournaments').then(r=>r.json()).then(setT)
  }

  useEffect(()=>{load()},[])

  async function createT(e){
    e.preventDefault()
    const name = e.target.name.value
    const generate = e.target.generate.checked
    await fetch('/api/tournaments', {method:'POST', headers:authHeaders(), body: JSON.stringify({name, generate_fixtures: generate})})
    load()
  }

  async function login(e){
    e.preventDefault()
    const username = e.target.username.value
    const password = e.target.password.value
    const r = await fetch('/api/auth/login', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({username,password})})
    const j = await r.json()
    if(j.access_token){ localStorage.setItem('token', j.access_token); setUser(username); }
  }

  return (
    <div style={{padding:20,fontFamily:'Arial'}}>
      <h1>FantaCalcio (Vite React)</h1>
      {!user && <form onSubmit={login}><input name="username" placeholder="user" required/><input name="password" type="password" placeholder="pwd" required/><button>Login</button></form>}
      <form onSubmit={createT}><input name="name" placeholder="Nome torneo" required/><label><input type="checkbox" name="generate"/> Generate fixtures</label><button>Crea torneo</button></form>
      <ul>{tournaments.map(t=> <li key={t.id}><a href="#" onClick={()=>setSelected(t)}>{t.name}</a></li>)}</ul>
      {selected && <TournamentView tournament={selected} back={()=>{setSelected(null); load()}} />}
    </div>
  )
}
