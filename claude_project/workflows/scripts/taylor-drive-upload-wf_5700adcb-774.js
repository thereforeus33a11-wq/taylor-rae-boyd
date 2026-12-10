export const meta = {
  name: 'taylor-drive-upload',
  description: 'Upload the prepared Taylor work set (236 files, each under 10 MB) into the user\'s Google Drive folder tree, logging every file id',
  phases: [ { title: 'Folders', detail: 'create the folder tree, rename 06' }, { title: 'Upload', detail: 'three uploaders by folder group' } ],
}
const P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/drive_pkg'
const ROOT = '1MIez2kzmnO5xKAzJjW6vpBXFjO1pCObJ'
const COMMON = `
You are uploading files into the user's own Google Drive (they asked for it) with the Google Drive connector tools. Load them first with
ToolSearch: "select:mcp__Google_Drive__create_file,mcp__Google_Drive__update_file,mcp__Google_Drive__search_files" (names may differ
slightly; search "google drive create" if needed). Never trash or delete anything. Never upload anything that is not in the manifest.
The connector's create_file takes the file content as a FILE REFERENCE: set base64Content to the row's "ref" value exactly
(sha256:<hex>:<absolute path>); do not type base64 yourself. Set contentMimeType to the row's mime, title to the row's title, parentId to the
folder id. For rows with "convert": true (Markdown), set contentMimeType "text/markdown" and leave conversion on so it becomes a Google
Doc; if that call errors, retry once with disableConversionToGoogleType true. For every other row set disableConversionToGoogleType true.
Uploads are limited to 10 MB; all rows are under it. If a call fails, retry once; if it fails again, log the error and continue.
Manifest: ${P}/manifest.json (a list of rows: folder, path, title, mime, convert, ref, bytes, row). Folder ids: ${P}/folder_ids.json.`

phase('Folders')
const f = await agent(`${COMMON}
YOUR STEP: create the folder tree under the user's folder "Taylor" (id ${ROOT}) and write ${P}/folder_ids.json mapping each manifest
"folder" key to a Drive folder id. Existing folders (reuse, do not recreate): key "01" = 11fsLRrheqlVjMRDkxnj-6UiHPZVoZWmx
("01 Art - current (v14, in progress)"), key "06" = 1-xKApAIFkjWvirQcEVBqfTGi2ZiUKuYp: rename it with update_file to
"06 Code, tools, notes and logs (zipped)" (if the rename is refused, leave it and say so).
Create (mimeType/contentMimeType application/vnd.google-apps.folder): "02 Art - every version" in the root, "03 Docs, spec, decisions,
research" in the root, "04 Voice" in the root, "05 Live app (phone)" in the root (key "05", no files yet). Then for every manifest key with
a slash (e.g. "02/v13", "03/your docs (corrected copies)", "04/clips to listen to") create a subfolder named by the part after the slash
inside its parent; keys "03" and "04" with no slash map to those parent folders themselves. Check every manifest folder key has an id.
Return the JSON mapping.`, { label: 'drive:folders', phase: 'Folders', schema: { type: 'object', properties: { ids: { type: 'object' }, notes: { type: 'string' } }, required: ['ids'] } })
if (!f || !f.ids) return { error: 'folder step failed', f }
phase('Upload')
const groups = [
  ['A', 'rows whose folder starts with "01" or "02/v" (current art and the finals of every version)'],
  ['B', 'rows whose folder is "02/zz rejected and failed attempts (contact sheets)" or starts with "03"'],
  ['C', 'rows whose folder starts with "04" or is "06"'],
]
const up = await parallel(groups.map(([k, which]) => () => agent(`${COMMON}
YOUR STEP: upload ${which}, in row order. Log each result as one JSON line {"row":n,"title":...,"id":...,"viewUrl":...,"error":null} appended to
${P}/results_${k}.jsonl (create it; if it already has a row with an id, skip that row: this makes the step resumable). At the end, count
the rows you were given, uploaded and failed.`, { label: `drive:upload-${k}`, phase: 'Upload',
  schema: { type: 'object', properties: { given: { type: 'number' }, uploaded: { type: 'number' }, failed: { type: 'array', items: { type: 'string' } } }, required: ['given', 'uploaded', 'failed'] } })))
return { folders: f, up }
