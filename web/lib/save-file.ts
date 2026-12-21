/** Propose d'enregistrer un fichier fabriqué dans la page. */
export function saveFile(name: string, content: BlobPart, type = "text/plain;charset=utf-8") {
  const address = URL.createObjectURL(new Blob([content], { type }));
  const link = Object.assign(document.createElement("a"), { href: address, download: name });
  link.click();
  URL.revokeObjectURL(address);
}
