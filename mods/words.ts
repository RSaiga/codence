const en = {
  done: (done: number, total: number, item: string) => `Done ${done}/${total}: ${item}`,
  allDone: (branch: string) => `codence: every item on the ${branch} list is done`,
  opened: 'Opened the codence progress panel.',
  parked: (count: number) => `parked ${count}`,
  noList: 'No codence list for this branch.',
  left: (left: number) => (left === 0 ? 'All done' : `${left} left`),
  scenario: 'Scenario',
  current: 'In progress',
  none: 'none',
  lastDone: 'Last done',
  parkedCount: (count: number) => `${count} parked`,
  decisions: (count: number, latest?: string) => `${count} decisions · latest: ${latest}`,
  activity: 'Recent activity',
  nothing: 'Nothing yet',
  changes: (count: number) => `${count} uncommitted changes`,
  more: (count: number) => `${count} more`,
  commits: 'Recent commits',
}

const ja: typeof en = {
  done: (done, total, item) => `済み ${done}/${total}: ${item}`,
  allDone: branch => `codence: ${branch} のリストがすべて済みました`,
  opened: 'codence の進み具合のパネルを開きました。',
  parked: count => `保留 ${count}`,
  noList: 'このブランチの codence のリストはありません。',
  left: left => (left === 0 ? 'すべて済み' : `残り ${left}`),
  scenario: 'シナリオ',
  current: '作業中',
  none: 'なし',
  lastDone: '直前に済んだ',
  parkedCount: count => `保留 ${count} 件`,
  decisions: (count, latest) => `判断 ${count} 件 · 最新: ${latest}`,
  activity: '最近の動き',
  nothing: 'まだありません',
  changes: count => `コミットしていない変更 ${count} 件`,
  more: count => `ほか ${count} 件`,
  commits: '最近のコミット',
}

export type Words = typeof en

const LANGUAGE = /^language:\s*["']?([A-Za-z-]+)/m

export function wordsFor(profile: string | undefined): Words {
  const language = profile ? LANGUAGE.exec(profile)?.[1] : undefined

  return language?.toLowerCase().startsWith('ja') ? ja : en
}
