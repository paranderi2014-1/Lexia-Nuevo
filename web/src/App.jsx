import { Navigate, Route, Routes } from 'react-router-dom';
import Layout from '@/components/Layout.jsx';
import { useAuth } from '@/lib/auth.jsx';
import Home from '@/pages/Home.jsx';
import Dashboard from '@/pages/Dashboard.jsx';
import Chat from '@/pages/Chat.jsx';
import Login from '@/pages/Login.jsx';
import Register from '@/pages/Register.jsx';
import Forgot from '@/pages/Forgot.jsx';
import Nucleo from '@/pages/Nucleo.jsx';
import Expedientes from '@/pages/Expedientes.jsx';
import Redactor from '@/pages/Redactor.jsx';
import Auditoria from '@/pages/Auditoria.jsx';
import Calculadora from '@/pages/Calculadora.jsx';
import Biblioteca from '@/pages/Biblioteca.jsx';
import Diccionario from '@/pages/Diccionario.jsx';
import Enlaces from '@/pages/Enlaces.jsx';
import Ciudadano from '@/pages/Ciudadano.jsx';
import Pendiente from '@/pages/Pendiente.jsx';

function Privado({ children, rail = true }) {
  const { user, cargando } = useAuth();
  if (cargando) {
    return (
      <Layout>
        <p className="small muted">Verificando sesión…</p>
      </Layout>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <Layout rail={rail}>{children}</Layout>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout><Home /></Layout>} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/forgot-password" element={<Forgot />} />
      <Route path="/dashboard" element={<Privado><Dashboard /></Privado>} />
      <Route path="/ChatLeyPy" element={<Privado rail={false}><Chat /></Privado>} />
      <Route path="/nucleo" element={<Privado><Nucleo /></Privado>} />
      <Route path="/expedientes" element={<Privado><Expedientes /></Privado>} />
      <Route path="/redactor" element={<Privado><Redactor /></Privado>} />
      <Route path="/auditoria" element={<Privado><Auditoria /></Privado>} />
      <Route path="/calculadora" element={<Privado><Calculadora /></Privado>} />
      <Route path="/biblioteca" element={<Layout><Biblioteca /></Layout>} />
      <Route path="/diccionario" element={<Layout><Diccionario /></Layout>} />
      <Route path="/enlaces-interes" element={<Layout><Enlaces /></Layout>} />
      <Route path="/ciudadano" element={<Layout><Ciudadano /></Layout>} />
      <Route
        path="/liquidaciones"
        element={
          <Layout>
            <Pendiente
              titulo="Liquidación laboral"
              detalle="El cálculo de liquidación (preaviso, indemnización, vacaciones y aguinaldo) está en la hoja de ruta como módulo propio. El núcleo ya recupera los artículos 87, 91, 218 y 243 del Código del Trabajo y el redactor genera la estructura de la demanda laboral."
            />
          </Layout>
        }
      />
      <Route path="/visor-expedientes" element={<Navigate to="/expedientes" replace />} />
      <Route
        path="*"
        element={
          <Layout>
            <Pendiente titulo="Página no encontrada" detalle="La ruta solicitada no existe en la plataforma." />
          </Layout>
        }
      />
    </Routes>
  );
}
