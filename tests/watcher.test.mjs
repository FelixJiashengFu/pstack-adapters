import assert from 'node:assert/strict'
import { test } from 'node:test'
import { main, parseArgs } from '../dist/universal/skills/pstack-poteto-mode/scripts/watch-pr/cli.ts'

function fixture() {
  const calls = [], stdout = [], stderr = []
  return {
    calls, stdout, stderr,
    runtime: {
      stdout: value => stdout.push(value),
      stderr: value => stderr.push(value),
      clock: {
        now: () => 0, observedAt: () => '2026-12-29T00:00:00.000Z',
        sleep: () => assert.fail('unexpected polling')
      },
      reader: {
        async pullRequest(context) {
          calls.push(context.number)
          return {context, state:'MERGED', mergedAt:'2026-12-29T00:00:00Z', headRefOid:'test-head'}
        }
      }
    }
  }
}

test('watcher preserves defaults and accepted formats', () => {
  assert.deepEqual(parseArgs([]), {
    owner:null, repo:null, pr:null, mode:'single', stackPrs:[], statusOnly:false, pretty:false,
    polling:{interval:60, sweepInterval:300, timeout:0, maxQueryErrors:5, allowDraft:false}
  })
  const result = parseArgs(['--pr', '#12', '--queued-stack', '--stack-prs=#10, 11,#12',
    '--interval', '2.5', '--sweep-interval', '30', '--timeout', '5',
    '--max-query-errors', '3', '--allow-draft', '--pretty'])
  assert.equal(result.pr, 12)
  assert.deepEqual(result.stackPrs, [10, 11, 12])
  assert.equal(result.mode, 'queued-stack')
  assert.equal(result.pretty, true)
  assert.deepEqual(result.polling, {interval:2.5,sweepInterval:30,timeout:5,maxQueryErrors:3,allowDraft:true})
  assert.equal(parseArgs(['--stack']).mode, 'stack')
})

test('help and invalid arguments never call GitHub', async () => {
  for (const argv of [['--help'], ['-h'], ['--unknown'], ['--interval','0'], ['--sweep-interval','-1'],
    ['--timeout','-1'], ['--timeout='], ['--max-query-errors','1.5'], ['--stack','--queued-stack'],
    ['--stack-prs','1,2'], ['--queued-stack','--stack-prs','1,#1'], ['--queued-stack','--stack-prs',''],
    ['--pr', '0'], ['--pr', '1.5'], ['--pr', '#'], ['--repo']]) {
    const {runtime, stdout, stderr, calls} = fixture()
    const help = argv[0] === '--help' || argv[0] === '-h'
    assert.equal(await main(argv, runtime), help ? 0 : 64, String(argv))
    assert.deepEqual(calls, [])
    if (help) assert.match(stdout.join(''), /Usage: watch-pr/)
    else {
      assert.equal(stdout.length, 0)
      assert.match(stderr.join(''), /error:/)
    }
  }
})

test('single snapshot and frozen queue use the original reader and status engine', async () => {
  for (const options of [['--pr','5'], ['--queued-stack','--stack-prs','3,4,5']]) {
    const {runtime, stdout, stderr, calls} = fixture()
    assert.equal(await main(['--owner','owner','--repo','repo','--status-only', ...options], runtime), 0)
    const result = JSON.parse(stdout.join(''))
    assert.equal(result.kind, 'STATUS')
    assert.equal(result.mode, options[0] === '--pr' ? 'single' : 'queued-stack')
    assert.deepEqual(calls, options[0] === '--pr' ? [5] : [3,4,5])
    assert.deepEqual(stderr, [])
  }
})
