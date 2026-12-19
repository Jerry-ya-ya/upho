// Read the actual python-pptx output; never replace the editable original.
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {execFileSync} from 'node:child_process';
const root=path.dirname(fileURLToPath(import.meta.url));
const runtime=process.env.ARTIFACT_NODE_MODULES;
if(!runtime)throw Error('Set ARTIFACT_NODE_MODULES to the bundled node_modules path.');
process.env.RUNTIME_NODE_MODULES??=runtime;
const {PresentationFile,FileBlob}=await import(pathToFileURL(path.join(runtime,'@oai/artifact-tool/dist/artifact_tool.mjs')).href);
const deck=await PresentationFile.importPptx(await FileBlob.load(path.join(root,'UPHO_PINN_Presentation.pptx')));
if(deck.slides.items.length!==11)throw Error('Expected 11 rendered slides');
await fs.mkdir(path.join(root,'preview'),{recursive:true});
for(const [i,slide] of deck.slides.items.entries()){
 const png=await deck.export({slide,format:'png',scale:2});
 await fs.writeFile(path.join(root,'preview',`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
}
execFileSync(process.env.ARTIFACT_PYTHON||'python',[path.join(root,'export_pdf.py')],{stdio:'inherit'});
console.log('Rendered 11 previews from PPTX and exported PDF.');
