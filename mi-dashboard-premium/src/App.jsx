import React, { useState } from 'react';
import { UserPlus, Database, Clock, CheckCircle2, Calendar, Users, Send, Loader2 } from 'lucide-react';

export default function MedicalDashboard() {
  const hoyStr = new Date().toLocaleDateString('es-ES');

  // Estado inicial
  const [pacientes, setPacientes] = useState([
    { id: 1, nombre: "Juan Pérez", telefonoFull: "34600000001", procedimiento: "Rinoplastia", registro: "23/03/2026", activacion: hoyStr, enviado: true },
    { id: 2, nombre: "María García", telefonoFull: "34600000002", procedimiento: "Aumento de pecho", registro: "23/03/2026", activacion: hoyStr, enviado: true },
  ]);

  const [nuevoPaciente, setNuevoPaciente] = useState({
    nombre: '', prefijo: '34', telefono: '', procedimiento: ''
  });

  // NUEVO: Estado para saber si estamos enviando datos a Render
  const [cargando, setCargando] = useState(false);

  const enviadosHoy = pacientes.filter(p => p.enviado && p.activacion === hoyStr).length;
  const pendientes = pacientes.filter(p => !p.enviado).length;

  // NUEVA LÓGICA DE CONEXIÓN AL BACKEND
  const registrar = async (e) => {
    e.preventDefault();
    if (!nuevoPaciente.nombre || !nuevoPaciente.telefono) return;

    setCargando(true); // Cambiamos el botón a modo "Cargando"

    const telefonoCompleto = `${nuevoPaciente.prefijo}${nuevoPaciente.telefono}`;
    
    // Empaquetamos los datos EXACTAMENTE como los pide tu Backend en Python
    const datosParaElBot = {
      clinic_id: "clinica_demo", 
      name: nuevoPaciente.nombre,
      phone: telefonoCompleto,
      treatment: nuevoPaciente.procedimiento || "Consulta General"
    };

    try {
      // 🚀 EL DISPARO HACIA RENDER
      const respuesta = await fetch('https://triage-bot-medico.onrender.com/patients/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(datosParaElBot)
      });

      if (respuesta.ok) {
        // Si Render dice que OK, lo mostramos en nuestra tabla local
        const data = await respuesta.json();
        const fechaHoy = new Date();
        const fechaActivacionObj = new Date();
        fechaActivacionObj.setDate(fechaHoy.getDate() + 2);

        const entry = {
          id: data.internal_id || Date.now(),
          nombre: nuevoPaciente.nombre,
          telefonoFull: telefonoCompleto,
          procedimiento: nuevoPaciente.procedimiento || "Consulta General",
          registro: fechaHoy.toLocaleDateString('es-ES'),
          activacion: fechaActivacionObj.toLocaleDateString('es-ES'),
          enviado: false
        };

        setPacientes([entry, ...pacientes]);
        setNuevoPaciente({ nombre: '', prefijo: '34', telefono: '', procedimiento: '' });
        alert("✅ Paciente registrado en la base de datos del Bot correctamente.");
      } else {
        alert("❌ Error del servidor. Revisa los logs de Render.");
      }
    } catch (error) {
      console.error("Error de red:", error);
      alert("❌ No se pudo conectar con Render. ¿Está el servidor encendido?");
    } finally {
      setCargando(false); // Devolvemos el botón a la normalidad
    }
  };

  return (
    <div className="flex h-screen bg-gray-50 text-gray-900 font-sans">
      <aside className="w-64 bg-slate-900 text-white p-6 hidden md:block">
        <div className="flex items-center gap-3 mb-8 pb-6 border-b border-slate-800">
          <Database className="text-blue-400" />
          <span className="font-bold text-xl">MedTriage</span>
        </div>
        <div className="bg-blue-600 p-3 rounded-xl flex items-center gap-3 text-sm font-bold">
          <UserPlus size={18} /> Registro
        </div>
      </aside>

      <main className="flex-1 p-8 overflow-y-auto">
        <div className="max-w-5xl mx-auto space-y-8">
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
              <Send className="text-emerald-500 mb-2" />
              <p className="text-xs font-bold text-gray-400 uppercase">Enviados Hoy</p>
              <h3 className="text-2xl font-black">{enviadosHoy}</h3>
            </div>
            <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
              <Clock className="text-amber-500 mb-2" />
              <p className="text-xs font-bold text-gray-400 uppercase">Pendientes (48h)</p>
              <h3 className="text-2xl font-black">{pendientes}</h3>
            </div>
            <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
              <Users className="text-blue-500 mb-2" />
              <p className="text-xs font-bold text-gray-400 uppercase">Total Pacientes</p>
              <h3 className="text-2xl font-black">{pacientes.length}</h3>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="bg-white p-6 rounded-3xl shadow-lg border border-gray-100">
              <h3 className="font-bold text-lg mb-6">Añadir Paciente</h3>
              <form onSubmit={registrar} className="space-y-4">
                <input 
                  className="w-full p-3 bg-gray-50 border border-gray-200 rounded-xl outline-none focus:border-blue-500"
                  placeholder="Nombre" 
                  value={nuevoPaciente.nombre}
                  onChange={e => setNuevoPaciente({...nuevoPaciente, nombre: e.target.value})}
                  disabled={cargando}
                />
                <div className="flex gap-2">
                  <input 
                    className="w-16 p-3 bg-gray-50 border border-gray-200 rounded-xl text-center font-bold"
                    placeholder="34" 
                    value={nuevoPaciente.prefijo}
                    onChange={e => setNuevoPaciente({...nuevoPaciente, prefijo: e.target.value})}
                    disabled={cargando}
                  />
                  <input 
                    className="flex-1 p-3 bg-gray-50 border border-gray-200 rounded-xl outline-none focus:border-blue-500"
                    placeholder="Teléfono" 
                    value={nuevoPaciente.telefono}
                    onChange={e => setNuevoPaciente({...nuevoPaciente, telefono: e.target.value})}
                    disabled={cargando}
                  />
                </div>
                <input 
                  className="w-full p-3 bg-gray-50 border border-gray-200 rounded-xl outline-none focus:border-blue-500"
                  placeholder="Procedimiento (Ej: Rinoplastia)" 
                  value={nuevoPaciente.procedimiento}
                  onChange={e => setNuevoPaciente({...nuevoPaciente, procedimiento: e.target.value})}
                  disabled={cargando}
                />
                
                {/* BOTÓN MÁGICO */}
                <button 
                  type="submit"
                  disabled={cargando}
                  className={`w-full font-bold py-3 rounded-xl transition-all flex justify-center items-center gap-2
                    ${cargando ? 'bg-slate-400 text-slate-100 cursor-not-allowed' : 'bg-slate-900 text-white hover:bg-blue-600'}`}
                >
                  {cargando ? (
                    <><Loader2 className="animate-spin" size={20} /> Conectando...</>
                  ) : (
                    'Guardar y Programar Bot'
                  )}
                </button>
              </form>
            </div>

            <div className="lg:col-span-2 bg-white rounded-3xl border border-gray-200 overflow-hidden shadow-sm">
              <table className="w-full text-left">
                <thead className="bg-gray-50 text-[10px] uppercase text-gray-400 font-bold">
                  <tr>
                    <th className="p-4">Paciente</th>
                    <th className="p-4">Teléfono</th>
                    <th className="p-4">Envío</th>
                    <th className="p-4 text-center">Estado</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100 text-sm">
                  {pacientes.map(p => (
                    <tr key={p.id} className="hover:bg-blue-50/20">
                      <td className="p-4">
                        <span className="font-bold block">{p.nombre}</span>
                        <span className="text-[10px] text-gray-400 uppercase">{p.procedimiento}</span>
                      </td>
                      <td className="p-4 font-mono text-blue-600">+{p.telefonoFull}</td>
                      <td className="p-4 flex items-center gap-1 text-gray-500"><Calendar size={12}/> {p.activacion}</td>
                      <td className="p-4 text-center">
                        <span className={`px-2 py-1 rounded-full text-[9px] font-black uppercase ${p.enviado ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'}`}>
                          {p.enviado ? 'Enviado' : 'Espera'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}