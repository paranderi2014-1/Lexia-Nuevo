// Base de conocimiento local del Chat Ley Py: respuestas orientativas con artículos citados.

export const RESPUESTAS_CHAT = [
  {
    claves: ['despido', 'indemniz', 'desahucio'],
    texto:
      'En un despido injustificado corresponde la indemnización del art. 91 del Código del Trabajo: quince jornales por cada año de servicio hasta cinco años y doce jornales por cada año excedente, además del preaviso del art. 87 si no se otorgó.',
  },
  {
    claves: ['amparo'],
    texto:
      'El amparo (art. 134 de la Constitución Nacional) procede ante un acto u omisión ilegítimo de autoridad o particular que lesiona un derecho constitucional, cuando no existe otra vía idónea y la urgencia es manifiesta. Se individualiza el derecho conculcado, se relatan los hechos y se pide el restablecimiento con medida cautelar si corresponde.',
  },
  {
    claves: ['plazo', '148', 'vencimiento', 'contestar'],
    texto:
      'El art. 148 del Código Procesal Civil cuenta los plazos en días hábiles: excluye sábados, domingos y feriados oficiales de la CSJ. El vencimiento opera a las 18:00 hs de Paraguay y, si cae en día inhábil, se corre al siguiente día hábil.',
  },
  {
    claves: ['alimento'],
    texto:
      'La obligación alimentaria se rige por el Código Civil (Ley 1680/01). Se acredita el vínculo de filiación, las necesidades del alimentado y la capacidad económica del obligado; puede pedirse cuota provisoria desde la presentación (arts. 94 y ss.).',
  },
  {
    claves: ['usucapi', 'prescripci', 'posesi'],
    texto:
      'La usucapión se regula en los arts. 1979 y siguientes del Código Civil: se prueban la posesión, el ánimo de dueño, la continuidad y la pacificidad durante el plazo legal, con individualización del inmueble.',
  },
  {
    claves: ['plazo', '148', 'vencimiento', 'habiles'],
    texto:
      'El art. 148 del Código Procesal Civil cuenta los plazos en días hábiles: se excluyen sábados, domingos y feriados oficiales de la CSJ. El vencimiento opera a las 18:00 hs de Paraguay y, si cae en día inhábil, se corre al siguiente día hábil.',
  },
  {
    claves: ['alimento'],
    texto:
      'La obligación alimentaria se rige por el Código Civil (Ley 1680/01). Se acredita el vínculo de filiación, las necesidades del alimentado y la capacidad económica del obligado; puede pedirse cuota provisoria desde la presentación (arts. 94 y ss.).',
  },
  {
    claves: ['usucapi', 'prescripci', 'posesi'],
    texto:
      'La usucapión se regula en los arts. 1979 y siguientes del Código Civil. Se deben probar la posesión, el ánimo de dueño, la continuidad y la pacificidad durante el plazo legal, e individualizar el inmueble con fracción, superficie, linderos y datos catastrales.',
  },
  {
    claves: ['plazo', '148', 'vencimiento'],
    texto:
      'El art. 148 del Código Procesal Civil cuenta los plazos en días hábiles: se excluyen sábados, domingos y feriados oficiales de la CSJ. El vencimiento opera a las 18:00 hs de Paraguay y, si cae en día inhábil, se corre al siguiente día hábil.',
  },
  {
    claves: ['aguinaldo', '243'],
    texto:
      'El aguinaldo (art. 243 del Código del Trabajo) equivale a un doceavo del total de remuneraciones devengadas en el año por cada mes trabajado, y se abona antes del 31 de diciembre.',
  },
  {
    claves: ['vacacion', '218'],
    texto:
      'Las vacaciones (art. 218 del Código del Trabajo) son de doce días hábiles por cada año de servicio, proporcionales cuando no se completó el año.',
  },
  {
    claves: ['preaviso', ' 87'],
    texto:
      'El preaviso del art. 87 del Código del Trabajo es de 30 días con menos de un año de servicio, 45 días de uno a cinco años, 60 entre cinco y diez y 90 días con más de diez años.',
  },
  {
    claves: ['alimento'],
    texto:
      'La obligación alimentaria se rige por el Código Civil (Ley 1680/01). Se acreditan el vínculo de filialidad, las necesidades del alimentado y la capacidad económica del obligado, y puede pedirse cuota provisoria desde la presentación (arts. 94 y ss.).',
  },
  {
    claves: ['usucapi', 'prescripci', 'posesi'],
    texto:
      'La usucapión se regula en los arts. 1979 y siguientes del Código Civil. Se deben probar la posesión, el ánimo de dueño, la continuidad y la pacificidad durante el plazo legal.',
  },
  {
    claves: ['laboral', 'contrato', 'trabajo'],
    texto:
      'En materia laboral los artículos clave son: art. 87 (preaviso), art. 91 (indemnización por despido injustificado), art. 218 (vacaciones) y art. 243 (aguinaldo) del Código del Trabajo.',
  },
];

export const SUGERENCIAS_CHAT = [
  'Indemnización por despido injustificado',
  '¿Cuándo procede el amparo?',
  'Plazo para contestar demanda Art. 148',
  'Aguinaldo y vacaciones proporcionales',
];

// Respuesta local: la primera coincidencia por palabra clave, o una guía de uso.
export function responderConsulta(mensaje) {
  const texto = String(mensaje || '').toLowerCase();
  const encontrada = RESPUESTAS_CHAT.find((r) => r.claves.some((clave) => texto.includes(clave)));
  if (encontrada) {
    return `${encontrada.texto}\n\nRespuesta orientativa: verificá siempre el texto vigente en el BACN antes de presentar el escrito.`;
  }
  return 'Todavía no tengo una respuesta verificada para esa consulta. Probá con «despido», «amparo», «plazos», «alimentos» o «aguinaldo», o escribinos por WhatsApp al +595 983 649 896 para que lo revise un abogado.';
}
