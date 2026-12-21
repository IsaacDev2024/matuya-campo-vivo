import test from 'node:test'
import assert from 'node:assert/strict'
import {activity,occupation,speaking,openHands,usesHands} from '../../web/ocupaciones.js'

test('Un destino o una profesión no ejecutan la actividad al caminar',()=>{
 assert.equal(occupation('En camino'),'marcha')
 assert.equal(activity('En camino'),undefined)
 for(const label of ['Resiembra','Regar','Auxilio vial','Horno','Medicina','',null,undefined,31]){
   assert.equal(occupation(label),null)
   assert.equal(usesHands(label),false)
 }
 assert.equal(occupation('Llevando compost a P51'),'carretilla')
 assert.equal(occupation('Llevando bloques a la tienda'),'carretilla')
 assert.equal(occupation('Transportando mercancía'),'caja')
 assert.equal(occupation('Transporte'),'despacho')
})

test('Separar la fabricación, la compra y la atención de los puestos',()=>{
 assert.equal(occupation('Horneando pan'),'panadería')
 assert.equal(speaking('Horneando pan'),false)
 assert.equal(occupation('Comprando pan'),'compra de pan')
 assert.equal(occupation('Mercando temprano'),'compra')
 for(const a of ['Vendiendo en la madrugada','Administrando mercado','Atendiendo tienda','Comercio']){
   assert.equal(occupation(a),'venta')
 }
 assert.equal(occupation('Vigilando la plaza'),'vigilancia')
 assert.equal(occupation('Sirviendo comidas'),'bandeja')
 assert.equal(occupation('Atendiendo el café'),'café')
})

test('El público tiene las manos libres y no crea un segundo balón',()=>{
 assert.equal(occupation('Torneo de fútbol'),'público')
 assert.equal(openHands('Torneo de fútbol'),true)
 assert.equal(occupation('En la cancha'),'juego')
 assert.equal(occupation('Juego compartido'),'juego')
})

test('Las estaciones de trabajo se reconocen por la acción efectiva',()=>{
 const labels=['Moliendo maíz','Prensando palma','Haciendo queso','Trabajando en la bloquera',
   'Volteando compost','Taller','Enseñando','Asesorando cultivos','Atendiendo consulta','Aseándose']
 assert.equal(new Set(labels.map(occupation)).size,labels.length)
 for(const a of labels){
   assert.equal(speaking(a),false)
   assert.equal(openHands(a),false)
 }
})

test('Traslado, testigo, personal de auxilio y paciente se distinguen',()=>{
 assert.equal(occupation('Pidiendo ayuda a gritos'),'socorro')
 assert.equal(occupation('Llamando por ayuda'),'teléfono')
 assert.equal(occupation('Atendiendo accidente'),'ayuda')
 assert.equal(occupation('Trasladado al puesto de salud'),'traslado')
 assert.equal(occupation('Cargando a un herido al puesto'),'porte')
 assert.equal(occupation('Ambulancia en camino'),'transporte')
 assert.equal(occupation('Acompañando a un herido'),'acompañamiento')
})
