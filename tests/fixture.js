const C = require('../app/shared/core');

const settings = {
  nom: 'SOCIETE DEMO SARL', adresse: 'Lot II J 12 Ivandry', commune: 'ANTANANARIVO RENIVOHITRA', region: 'ANALAMANGA',
  telephone: '034 00 000 00', email: 'demo@example.com', nif: '4000000000', stat: '14100 11 2020 0 00000', rcs: '2020 B 00000',
  responsable: 'Responsable Démo', qualite: 'Gérant', bureau: '21TO TOAMASINA PORT',
};

function sample(type, mode = 'maritime') {
  const d = C.blank(type, mode, settings, { nom: 'Agent Démo' });
  const exp = type === 'export';
  Object.assign(d.partenaires[0], { nom: exp ? 'CLIENT EUROPE SAS' : 'SHANGHAI TEXTILE CO', adresse: '12 Harbour Road', pays: exp ? 'France' : 'Chine' });
  const p2 = Object.assign(C.newPartner(), { nom: 'SECOND PARTNER LTD', adresse: 'Zone 4', pays: 'Maurice' });
  d.partenaires.push(p2);
  Object.assign(d.factures[0], { numero: 'INV-2026-001', date: '2026-11-10' });
  d.factures.push(Object.assign(C.newInvoice(p2.id), { numero: 'INV-2026-002', date: '2026-11-12' }));
  Object.assign(d.refs[0], { numero: 'MEDU1234567', date: '2026-11-15' });
  Object.assign(d, {
    portChargement: exp ? 'TOAMASINA' : 'SHANGHAI', portDechargement: exp ? 'LE HAVRE' : 'TOAMASINA', navire: 'MSC IRENE', voyage: 'V407R',
    compagnie: 'MSC', pays: exp ? 'France' : 'Chine', bsc: 'BSC-998877', colis: '551', marchandise: exp ? 'GARMENTS' : 'WOVEN COTTON',
    poidsNet: '21000', d1: '2026-11-20', d2: '2026-12-15', d3: '2026-12-20', d4: '2026-12-22', regimes: [exp ? 'EX3' : 'IM5'],
    joints: C.joints(type, mode).slice(0, 5).map((nom) => ({ nom, nb: '1', original: true })), traitement: ['O.T I'],
    debutTraitement: '2026-12-01', remarques: 'Livraison urgente', refArticle: 'POLO 1001', mainOeuvre: '5000',
    transitaires: [Object.assign(C.newForwarder(), { nom: 'TRANSIT DEMO', adresse: 'Boulevard Joffre, Toamasina', nif: '3000000000', stat: '52290 31 2010 0 00000', telephone: '032 00 000 00' })],
  });
  Object.assign(d.dau[1], { numero: 'S121', date: '2026-12-20' });
  if (mode !== 'aerien') d.conteneurs.push(Object.assign(C.newContainer(d), { numero: 'MSCU1234567', plomb: 'FX12345', qte: '551', poids: '22000', volume: '65' }));
  for (let i = 0; i < 6; i++) {
    d.articles.push(C.calcArticle(Object.assign(C.newArticle(d), { designation: `ARTICLE DEMO ${i + 1}`, nomenclature: '52081200', qte: String(1000 + i * 100), pu: '4,5', annexe6: i < 3, parPiece: '1.25', facture: d.factures[i < 4 ? 0 : 1].id }), 'pu'));
  }
  if (exp) for (let i = 0; i < 5; i++) {
    d.intrants.push(Object.assign(C.newInput(d), { designation: `INTRANT ${i + 1}`, categorie: i === 4 ? 'local' : 'import', decl: `C${1000 + i}`, declDate: '2026-06-01', refImp: `SI-00${i}-26`, nomenclature: '60062200', entree: '20000', consomme: '5000', qte: '7500', unite: 'M', fob: '2500', pays: i === 4 ? 'Madagascar' : 'Chine' }));
  }
  return d;
}
module.exports = { settings, sample };
