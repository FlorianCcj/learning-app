// Version en cours (D-122) : fixée à la construction à partir de git, « dev » sinon.

export type Version = { version: string; commit: string | null };

function format({ version, commit }: Version): string {
  return commit && !version.includes(commit) ? `${version} · ${commit}` : version;
}

// « Web » et « API » s'écrivent pareil en français et en anglais (D-86).
export function describeVersions(web: Version, api: Version | null): string {
  const site = format(web);
  if (api === null) return site;
  const server = format(api);
  return site === server ? site : `Web ${site} — API ${server}`;
}
