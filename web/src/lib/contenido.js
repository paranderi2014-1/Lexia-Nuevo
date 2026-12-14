// Contenido de referencia del clon de LexIAParaguay.

export const DICCIONARIO = [
  { termino: 'Amparo', definicion: 'Acción constitucional frente a un acto u omisión ilegítimo que lesiona derechos, cuando no existe otra vía idónea y la urgencia es manifiesta (art. 134 CN).' },
  { id: 'd2', termino: 'Usucapión', definicion: 'Modo de adquirir el dominio por la posesión continuada durante el plazo legal (arts. 1979 y ss. del Código Civil).' },
  { id: 'd3', termino: 'Preaviso', definicion: 'Aviso previo que el empleador debe dar al trabajador antes del despido; si no lo otorga, corresponde su compensación en dinero (art. 87 CT).' },
  { id: 'd4', termino: 'Indemnización', definicion: 'Compensación económica por el despido injustificado, calculada por año de servicio (art. 91 del Código del Trabajo).' },
  { id: 'd5', termino: 'Aguinaldo', definicion: 'Un doceavo del total de remuneraciones devengadas en el año por cada mes trabajado (art. 243 del Código del Trabajo).' },
  { id: 'd6', termino: 'Vacaciones', definicion: 'Doce días hábiles de descanso por cada año de servicio, proporcionales al tiempo trabajado (art. 218 CT).' },
  { id: 'd7', termino: 'Rebeldía', definicion: 'Situación del demandado que no comparece a juicio dentro del plazo; habilita el pedido de rebeldía y sus efectos.' },
  { id: 'd8', termino: 'Prescripción', definicion: 'Extinción de la acción por el transcurso del tiempo fijado en la ley sin que el titular la haya ejercido.' },
  { id: 'd9', termino: 'Caducidad', definicion: 'Pérdida del derecho por no ejercerlo dentro del plazo perentorio fijado por la ley.' },
  { id: 'd10', termino: 'Tercería', definicion: 'Intervención de un tercero que alega un derecho propio sobre bienes discutidos en un juicio.' },
  { id: 'd11', termino: 'Sumilla', definicion: 'Rótulo breve que encabeza un escrito judicial e indica su objeto, por ejemplo «CONTESTA DEMANDA».' },
  { id: 'd12', termino: 'Carátula', definicion: 'Identificación del expediente con los nombres de las partes y el objeto del juicio.' },
  { id: 'd13', termino: 'Secreto profesional', definicion: 'Deber de reserva sobre los hechos conocidos por la actuación profesional del abogado (Ley 1333/98).' },
];

export const ENLACES = [
  {
    grupo: 'Poder Judicial',
    items: [
      { nombre: 'Portal del Poder Judicial', url: 'https://www.pj.gov.py/', detalle: 'Noticias, acordadas y servicios del Poder Judicial.' },
      { nombre: 'Portal de la Corte Suprema', url: 'https://www.csj.gov.py/portal', detalle: 'Sala de prensa, circulares y novedades de la CSJ.' },
      { nombre: 'Gestión judicial', url: 'https://www.csj.gov.py/gestion/', detalle: 'Mesas de entrada, turnos y gestión de causas.' },
    ],
  },
  {
    grupo: 'Sistemas y consultas CSJ',
    items: [
      { nombre: 'Acceso a sistemas', url: 'https://apps.csj.gov.py/login', detalle: 'Ingreso con usuario a los sistemas de la Corte.' },
      { nombre: 'Ingresos judiciales', url: 'https://apps.csj.gov.py/ingresos-judiciales', detalle: 'Consulta de ingresos y movimientos de expedientes.' },
      { nombre: 'Jurisprudencia', url: 'https://www.csj.gov.py/jurisprudencia/', detalle: 'Fallos y precedentes de las salas de la CSJ.' },
      { nombre: 'Legislación', url: 'https://www.csj.gov.py/legislacion/', detalle: 'Base legislativa oficial de la República.' },
    ],
  },
  {
    grupo: 'Catastro',
    items: [
      { nombre: 'Servicio Nacional de Catastro', url: 'https://www.catastro.gov.py/', detalle: 'Información catastral y trámites del SNC.' },
      { nombre: 'Catastro en línea', url: 'https://www.catastro.gov.py/servicio-linea/#!/', detalle: 'Consultas y servicios en línea del catastro.' },
    ],
  },
];

export const FERIADOS_2026 = [
  '2026-01-01',
  '2026-03-01',
  '2026-04-02',
  '2026-04-03',
  '2026-05-01',
  '2026-05-14',
  '2026-05-15',
  '2026-06-12',
  '2026-08-15',
  '2026-09-29',
  '2026-12-08',
  '2026-12-25',
];

export const GUIA_CIUDADANA = [
  {
    id: 'gc1',
    titulo: 'Alquileres',
    detalle: 'Contrato de alquiler, ajustes, depósito y entrega del inmueble.',
    pasos: [
      'Revisá el contrato: plazo, canon, ajuste y garantía.',
      'Guardá los recibos de pago y el inventario del inmueble.',
      'Ante falta de pago, el camino es la intimación fehaciente y luego el juicio de desalojo.',
    ],
  },
  {
    id: 'gc2',
    titulo: 'Consumo',
    detalle: 'Reclamos por productos o servicios defectuosos y cobros indebidos.',
    pasos: [
      'Conservá la factura y el comprobante del reclamo.',
      'Presentá el reclamo por escrito y guardá la constancia.',
      'Si no hay respuesta, podés acudir a la vía administrativa y luego a la judicial.',
    ],
  },
  {
    id: 'gc3',
    titulo: 'Contratos',
    detalle: 'Contratos de alquiler, mutuos, poderes y prestación de servicios.',
    pasos: [
      'Verificá la identidad y las facultades de quien firma.',
      'Definí objeto, precio, plazo y forma de pago por escrito.',
      'Conservá un ejemplar firmado por todas las partes.',
    ],
  },
  {
    id: 'gc4',
    titulo: 'Carta documento',
    detalle: 'Cartas documento, notas de reclamo y cálculos indicativos de montos adeudados.',
    pasos: [
      'Relatá los hechos con fechas y montos.',
      'Indicá qué pedís concretamente y el plazo para responder.',
      'Enviá por medio fehaciente y guardá la constancia de envío.',
    ],
  },
  {
    id: 'gc5',
    titulo: 'Desalojo',
    detalle: 'Intimación, juicio de desalojo y restitución del inmueble.',
    pasos: [
      'Ante falta de pago, el camino es la intimación fehaciente y luego el juicio de desalojo.',
      'La restitución se ejecuta con orden judicial, nunca por mano propia.',
      'Guardá el contrato, los recibos y las constancias de intimación.',
    ],
  },
  {
    id: 'gc6',
    titulo: 'Urgencias',
    detalle: 'Riesgo actual, violencia o delito en flagrancia.',
    pasos: [
      'Ante riesgo actual, llamá al 911 o acudí a la comisaría más cercana de inmediato.',
      'Pedí constancia de la denuncia y el número de causa.',
      'Después buscá asesoramiento jurídico profesional.',
    ],
  },
];
