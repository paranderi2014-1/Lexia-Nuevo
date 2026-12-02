// Datos de demostración del clon de LexIAParaguay (todo vive en el navegador).

export const CONTACTO = {
  autor: 'Abg. Cristhian Paranderi',
  email: 'abgparanderi1@gmail.com',
  telefono: '0982 649 896',
  telefono2: '0985 982 649 896',
  whatsapp: '595983649896',
  direccion: 'Félix Trujillo 6737 c/ San Ramón, Asunción, Paraguay',
};

export const FUEROS = [
  'Civil y Comercial',
  'Laboral',
  'Penal',
  'Niñez y Adolescencia',
  'Familia',
  'Tributario',
  'Constitucional',
  'Administrativo',
];

export const TIPOS_CLIENTE = [
  'Particular / Persona Física',
  'Empresa / Razón Social (S.A. / S.R.L.)',
  'Estudio Jurídico / Colega',
];

export const ESTADOS_EXPEDIENTE = ['En trámite', 'Audiencia', 'Sentencia', 'Archivado'];

export const FAQS = [
  {
    id: 'f1',
    question: '¿Cómo agendar una consulta jurídica?',
    answer:
      'Usá el formulario de Contacto Tiempo Real de esta página o escribinos por WhatsApp al +595 983 649 896. Toda consulta queda sellada con la hora oficial de Paraguay y respondemos en un plazo aproximado de 15 minutos en horario de oficina.',
  },
  {
    id: 'f2',
    question: '¿Atienden urgencias penales y niñez?',
    answer:
      'Sí. Contamos con guardia de urgencias 24/7 para el Fuero Penal y el Fuero de Niñez y Adolescencia. Para estos casos conviene escribir por WhatsApp indicando «urgente» en el primer mensaje.',
  },
  {
    id: 'f3',
    question: '¿Qué incluye LexIAParaguay PRO?',
    answer:
      'Chat Ley Py con citas de artículos, modo investigación con jurisprudencia de la CSJ, análisis de expedientes en PDF, redactor judicial, calculadora de plazos con feriados oficiales y biblioteca de modelos.',
  },
  {
    id: 'f4',
    question: '¿Cómo funciona el cálculo de plazos?',
    answer:
      'La calculadora aplica el art. 148 del Código Procesal Civil: excluye sábados, domingos y feriados oficiales de la CSJ, y fija el vencimiento a las 18:00 hs de Paraguay. Si el plazo cae en día inhábil, se corre al siguiente día hábil.',
  },
  {
    id: 'f5',
    question: '¿Mis datos están protegidos?',
    answer:
      'Sí. Las consultas se almacenan cifradas y solo las ve el equipo legal asignado. Rige el secreto profesional del abogado conforme a la Ley 1333/98 y la Ley 1969/02 de protección de datos personales.',
  },
  {
    id: 'f6',
    question: '¿Puedo exportar mis expedientes?',
    answer:
      'Sí. Cada análisis de expediente se puede descargar en formato de texto para incorporarlo a tu sistema de gestión, y los escritos generados se exportan listos para presentar ante el juzgado.',
  },
];

export const EXPEDIENTES = [
  {
    id: 'exp-1',
    caratula: 'Benítez c/ Transporte Guaraní S.A. s/ Indemnización por despido',
    numero: '1.245/2026',
    juzgado: 'Juzgado de Primera Instancia en lo Laboral – Asunción',
    fuero: 'Laboral',
    cliente: 'María Benítez',
    estado: 'En trámite',
    proximo_vencimiento: '2026-12-09',
    actuacion: 'Contestación de la demanda (art. 148 CPC)',
    abogado: 'Abg. Cristhian Paranderi',
  },
  {
    id: 'exp-2',
    caratula: 'González c/ Inmobiliaria del Este S.A. s/ Usucapión',
    numero: '3.412/2026',
    juzgado: 'Juzgado Civil y Comercial – Asunción',
    fuero: 'Civil y Comercial',
    cliente: 'Estudio Ines',
    estado: 'En trámite',
    proximo_vencimiento: '2026-12-15',
    actuacion: 'Ofrecimiento de pruebas',
    abogado: 'Abg. Diego Medina',
  },
  {
    id: 'exp-3',
    caratula: 'Ministerio Público c/ Rojas s/ Hurto agravado',
    numero: '8.907/2026',
    juzgado: 'Juzgado Penal de Garantías – Central',
    fuero: 'Penal',
    cliente: 'Carlos Rojas',
    estado: 'Audiencia',
    proximo_vencimiento: '2026-12-03',
    actuacion: 'Audiencia preliminar',
    abogado: 'Abg. Cristhian Paranderi',
  },
  {
    id: 'exp-4',
    caratula: 'Ojeda c/ Ojeda s/ Alimentos',
    numero: '2.118/2026',
    juzgado: 'Juzgado de Paz – Lambaré',
    fuero: 'Niñez y Adolescencia',
    cliente: 'Lucía Ojeda',
    estado: 'Sentencia',
    proximo_vencimiento: '2026-11-28',
    actuacion: 'Cuota provisoria (arts. 94 y ss. Ley 1680/01)',
    abogado: 'Abg. Gina López',
  },
  {
    id: 'exp-4',
    caratula: 'Aguayo c/ DNIT s/ Contencioso administrativo',
    numero: '4.551/2026',
    juzgado: 'Tribunal de Cuentas – Sala Civil',
    fuero: 'Tributario',
    cliente: 'Estudio Jurídico Paranderi',
    estado: 'En trámite',
    proximo_vencimiento: '2026-12-22',
    actuacion: 'Contestación de traslado',
    abogado: 'Abg. Cristhian Paranderi',
  },
  {
    id: 'exp-5',
    caratula: 'Ramírez c/ Ramírez s/ Divorcio de mutuo acuerdo',
    numero: '1.902/2026',
    juzgado: 'Juzgado de Familia – Asunción',
    fuero: 'Familia',
    cliente: 'María Benítez',
    estado: 'Archivado',
    proximo_vencimiento: null,
    actuacion: 'Sentencia homologada',
    abogado: 'Abg. Gina López',
  },
];

export const USUARIOS = [
  { id: 'u1', nombre: 'Abg. Cristhian Paranderi', email: 'paranderi2014@gmail.com', rol: 'Administración' },
  { id: 'u2', nombre: 'Abg. Gina López', email: 'gina.lopez@estudio.com.py', rol: 'Abogado' },
  { id: 'u3', nombre: 'Abg. Diego Medina', email: 'diego.medina@estudio.com.py', rol: 'Abogado' },
  { id: 'u4', nombre: 'María Benítez', email: 'maria.benitez@correo.com', rol: 'Ciudadano' },
  { id: 'u5', nombre: 'Lucía Ojeda', email: 'lucia.ojeda@correo.com', rol: 'Ciudadano' },
];

export const ROLES = [
  { id: 'admin', nombre: 'Administración', detalle: 'Acceso total a expedientes, usuarios y configuración.' },
  { id: 'abogado', nombre: 'Abogado', detalle: 'Accede a sus casos y clientes.' },
  { id: 'ciudadano', nombre: 'Ciudadano', detalle: 'Orientación, reclamos y documentos.' },
];

export const BIBLIOTECA = [
  {
    id: 'b1',
    categoria: 'Modelos',
    titulo: 'Demanda laboral',
    detalle: 'Estructura completa con preaviso, indemnización y ofrecimiento de pruebas.',
    destino: '/redactor',
  },
  {
    id: 'b2',
    categoria: 'Modelos',
    titulo: 'Contestación de demanda',
    detalle: 'Reconocimiento o negación punto por punto (arts. 226 y ss. CPC).',
    destino: '/redactor',
  },
  {
    id: 'b3',
    categoria: 'Modelos',
    titulo: 'Acción de amparo',
    titulo: 'Acción de amparo',
    detalle: 'Urgencia, derecho constitucional conculcado y petitorio con medida cautelar.',
    destino: '/redactor',
  },
  {
    id: 'b4',
    categoria: 'Modelos',
    titulo: 'Demanda de usucapión',
    detalle: 'Posesión, ánimo de dueño y descripción catastral del inmueble (arts. 1979 y ss. CC).',
    destino: '/redactor',
  },
  {
    id: 'b5',
    categoria: 'Modelos',
    titulo: 'Denuncia penal',
    descripcion: 'Relato circunstanciado del hecho y diligencias solicitadas.',
    destino: '/redactor',
  },
  { id: 'b6', categoria: 'Modelos', titulo: 'Recurso de apelación', descripcion: 'Agravios concretos y expresos (arts. 400 y ss. CPC).', destino: '/redactor' },
  { id: 'b7', categoria: 'Guías', titulo: 'Cómo calcular plazos procesales', descripcion: 'Art. 148 CPC: días hábiles, feriados de la CSJ y vencimiento a las 18:00 hs.', destino: '/calculadora' },
  { id: 'b8', categoria: 'Guías', titulo: 'Liquidación laboral paso a paso', descripcion: 'Preaviso (art. 87), indemnización (art. 91), vacaciones (art. 218) y aguinaldo (art. 243).', destino: '/liquidaciones' },
  { id: 'b9', categoria: 'Jurisprudencia', titulo: 'CSJ – Sala Constitucional: admisibilidad del amparo', descripcion: 'Criterio sobre urgencia y ausencia de otra vía idónea.', destino: '/enlaces-interes' },
];
