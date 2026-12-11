// Pemeriksaan konsistensi ontologi dengan reasoner HermiT (pemilik: Gibran).
//
// Memakai HermiT dan OWLAPI yang sama dengan yang dibundel Protégé 5.6.9, dijalankan lewat
// jjs (Nashorn) dari JRE bawaan Protégé. Contoh di Windows (Git Bash), dengan P = folder Protégé
// dan lib = isi folder lib/ dari bundles/owlapi-osgidistribution.jar dan automaton-*.jar dari
// plugins/org.semanticweb.hermit-*.jar yang sudah diekstrak:
//
//   "$P/jre/bin/jjs.exe" -J-Djava.class.path="$P/plugins/org.semanticweb.hermit-1.4.3.456.jar;\
//     $P/bundles/owlapi-osgidistribution.jar;$P/bundles/guava.jar;$P/bundles/slf4j-api.jar;\
//     $P/bundles/commons-io.jar;$P/bundles/jsr305.jar;\
//     $P/bundles/org.apache.servicemix.bundles.javax-inject.jar;lib/*" \
//     scripts/gibran/cek_hermit.js -- data/perpustakaan.owl
//
// Hasil pada ontologi v1.1 (11 Des 2026) dicatat di docs/protege/README.md.
var File = Java.type("java.io.File");
var OWLManager = Java.type("org.semanticweb.owlapi.apibinding.OWLManager");
var Reasoner = Java.type("org.semanticweb.HermiT.Reasoner");
var IRI = Java.type("org.semanticweb.owlapi.model.IRI");
var InferenceType = Java.type("org.semanticweb.owlapi.reasoner.InferenceType");
var m = OWLManager.createOWLOntologyManager();
var o = m.loadOntologyFromOntologyDocument(new File(arguments[0]));
var df = m.getOWLDataFactory();
print("Aksioma: " + o.getAxiomCount() + ", kelas: " + o.getClassesInSignature().size() +
      ", object property: " + o.getObjectPropertiesInSignature().size() +
      ", data property: " + o.getDataPropertiesInSignature().size() +
      ", individu: " + o.getIndividualsInSignature().size());
var r = new (Java.type("org.semanticweb.HermiT.ReasonerFactory"))().createReasoner(o);
print("Konsisten (" + r.getReasonerName() + " " + r.getReasonerVersion() + "): " + r.isConsistent());
r.precomputeInferences(InferenceType.CLASS_HIERARCHY, InferenceType.CLASS_ASSERTIONS, InferenceType.OBJECT_PROPERTY_ASSERTIONS);
print("Kelas tak terpenuhi (selain owl:Nothing): " + (r.getUnsatisfiableClasses().getEntitiesMinusBottom().size()));
var NS = "http://kelompok-3.org/perpustakaan#";
function ind(n) { return df.getOWLNamedIndividual(IRI.create(NS + n)); }
function op(n) { return df.getOWLObjectProperty(IRI.create(NS + n)); }
function nilai(s, p) {
  var out = [];
  r.getObjectPropertyValues(ind(s), op(p)).getFlattened().forEach(function (x) { out.push(x.getIRI().getShortForm()); });
  return out.sort().join(", ");
}
print("Edensor lanjutanDari: " + nilai("Edensor", "lanjutanDari"));
print("Edensor dilanjutkanOleh: " + nilai("Edensor", "dilanjutkanOleh"));
print("AndreaHirata menulis: " + nilai("AndreaHirata", "menulis"));
print("RinaWowor pernahMeminjam: " + nilai("RinaWowor", "pernahMeminjam"));
print("SemanticWebWorkingOntologist berkaitanDengan: " + nilai("SemanticWebWorkingOntologist", "berkaitanDengan"));
var fiksi = r.getInstances(df.getOWLClass(IRI.create(NS + "BukuFiksi")), false).getFlattened().size();
var orang = r.getInstances(df.getOWLClass(IRI.create(NS + "Orang")), false).getFlattened().size();
print("Instans BukuFiksi: " + fiksi + ", instans Orang: " + orang);
