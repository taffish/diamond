#!/usr/bin/python3
"""Fresh offline functional probes with synthetic, non-biological fixtures."""
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import tarfile
import tempfile

rng = random.Random(227)
P1, P2 = [''.join(rng.choices('ACDEFGHIKLMNPQRSTVWY', k=180)) for _ in range(2)]
CODONS = dict(zip('ACDEFGHIKLMNPQRSTVWY',
    'GCT TGT GAT GAA TTT GGT CAT ATT AAA CTG ATG AAT CCT CAA CGT TCT ACT GTT TGG TAT'.split()))
LAST_COMMAND = ('not-started', '', 0)


def require(ok, message):
    if not ok:
        stage, output, code = LAST_COMMAND
        print(f'diamond-smoke: last-command stage={stage} exit={code}', file=sys.stderr)
        print('\n'.join(output.splitlines()[-100:]), file=sys.stderr)
        raise ValueError(message)


def run(stage, *argv, fail=False):
    global LAST_COMMAND
    result = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    LAST_COMMAND = (stage, result.stdout, result.returncode)
    if (result.returncode != 0) != fail:
        print(f'diamond-smoke: stage={stage} exit={result.returncode}', file=sys.stderr)
        print('\n'.join(result.stdout.splitlines()[-100:]), file=sys.stderr)
        raise SystemExit(result.returncode if result.returncode > 0 else (1 if result.returncode == 0 else 128 - result.returncode))
    return result.stdout


def fixture():
    Path('ref.faa').write_text(f'>ref1 synthetic full header\n{P1}\n>ref1_copy copied synthetic header\n{P1}\n>ref2 independent synthetic header\n{P2}\n')
    Path('query.faa').write_text(f'>q1 synthetic query\n{P1}\n')


def db():
    fixture()
    run('makedb', 'diamond', 'makedb', '--in', 'ref.faa', '-d', 'ref', '--threads', '1')
    require(Path('ref.dmnd').stat().st_size > 0, 'empty database')


def hits(path, *markers):
    text = Path(path).read_text()
    require(all(marker in text for marker in markers), 'missing result markers: ' + str(path))


def read_fasta(path):
    return [(r.splitlines()[0], ''.join(r.splitlines()[1:]))
            for r in Path(path).read_text().split('>')[1:]]


def resource_fixture():
    source = Path('source'); source.mkdir()
    (source / 'proteins.faa').write_text(f'>SYNTH001.1 synthetic fixture\n{P1}\n')
    (source / 'taxonmap.tsv').write_text('accession\taccession.version\ttaxid\tgi\nSYNTH001\tSYNTH001.1\t42\t0\n')
    nodes = ''.join(f'{node}\t|\t1\t|\t{rank}\t|\t\t|\t0\t|\t0\t|\t1\t|\t0\t|\t0\t|\t0\t|\t0\t|\t0\t|\t\t|\n' for node, rank in [(1, 'no rank'), (42, 'species')])
    names = '1\t|\troot\t|\t\t|\tscientific name\t|\n42\t|\tSynthetic fixture\t|\t\t|\tscientific name\t|\n'
    with tarfile.open(source / 'taxdump.tar.gz', 'w:gz') as archive:
        for name, data in [('nodes.dmp', nodes), ('names.dmp', names)]:
            member = tarfile.TarInfo(name); member.size = len(data.encode())
            archive.addfile(member, io.BytesIO(data.encode()))
    files = [dict(name=p.name, url='https://example.invalid/synthetic/' + p.name,
                  sha256=hashlib.sha256(p.read_bytes()).hexdigest(), size=p.stat().st_size,
                  **({'extract': ['nodes.dmp', 'names.dmp']} if p.suffix == '.gz' else {}))
             for p in sorted(source.iterdir())]
    recipe = dict(schema='taffish.diamond.recipe.v1', id='synthetic', version='1',
                  source='urn:taffish:synthetic-fixture', license='Synthetic engineering fixture, CC0-1.0.', files=files,
                  makedb=dict(input='proteins.faa', taxonmap='taxonmap.tsv', taxonnodes='nodes.dmp', taxonnames='names.dmp'))
    Path('recipe.json').write_text(json.dumps(recipe))
    return recipe


def main(mode):
    if mode == 'identity':
        require(run('version', 'diamond', 'version').strip() == 'diamond version 2.2.9', 'wrong runtime version')
        require('diamond v2.2.9.189' in run('banner', 'diamond', 'help'), 'wrong build banner')
        require(run('helper-version', 'diamond-db', '--version').strip() == 'diamond-db 2.2.9-r1', 'wrong helper version')
    elif mode == 'interfaces':
        help_text = run('help', 'diamond', 'help')
        require(all(word in help_text for word in ('makedb', 'blastp', 'blastx', 'linclust', 'cluster', 'countdistinct', 'recover')), 'incomplete command surface')
        usage = run('blastp-usage', 'diamond', 'blastp', fail=True)
        require(all(word in usage for word in ('--self', '--reseek-diags', '--no-reorder', '--no-mempool')), 'search options missing')
        usage = run('linclust-usage', 'diamond', 'linclust', fail=True)
        require(all(word in usage for word in ('--reps', '--linclust-minichunk', '--kmer-prefilter')), 'clustering options missing')
        require('requires a DAA' in run('view-usage', 'diamond', 'view', fail=True), 'missing view diagnostic')
        run('db-helper-help', 'diamond-db', '--help')
    elif mode == 'buildtime':
        db()
        run('tiny-protein', 'diamond', 'blastp', '-d', 'ref', '-q', 'query.faa', '-o', 'hits.tsv',
            '--threads', '1', '--max-target-seqs', '1', '--outfmt', '6', 'qseqid', 'sseqid')
        hits('hits.tsv', 'q1', 'ref1')
    elif mode == 'protein':
        db()
        require('Database' in run('dbinfo', 'diamond', 'dbinfo', '-d', 'ref.dmnd'), 'dbinfo failed')
        base = ['diamond', 'blastp', '-d', 'ref', '-q', 'query.faa', '--threads', '1', '--max-target-seqs', '1']
        for label, options in [('plain', []), ('sensitive', ['--very-sensitive']),
              ('reseek', ['--reseek-diags', '--reseek-xdrop', '20', '--word-threshold', '10', '--double-hit-window', '40', '--no-reorder', '--no-mempool'])]:
            run(label, *base, '-o', label + '.tsv', *options)
            hits(label + '.tsv', 'q1', 'ref1')
        run('upstream-zstd-boundary', *base, '-o', 'upstream.zst', '--compress', 'zstd')
        require(Path('upstream.zst').read_bytes().startswith(b'q1\t'), 'configured zstd boundary changed; review packaging')
        print('KNOWN_BUILD_LIMITATION: upstream default build: --compress zstd writes plain text; '
              'use the packaged zstd command separately, or --compress 1 for gzip.')
        run('packaged-zstd-output', 'zstd', '-q', 'plain.tsv', '-o', 'verified.zst')
        require(Path('verified.zst').read_bytes().startswith(bytes.fromhex('28b52ffd')), 'zstd magic absent')
        require(run('packaged-zstd-read', 'zstd', '-dc', 'verified.zst') == Path('plain.tsv').read_text(), 'zstd round trip')
        run('gzip-output', *base, '-o', 'hits.gz', '--compress', '1')
        with gzip.open('hits.gz', 'rt') as compressed:
            require('q1' in compressed.read(), 'invalid gzip output')
        with gzip.open('query.faa.gz', 'wt') as output:
            output.write(Path('query.faa').read_text())
        run('gzip-input', 'diamond', 'blastp', '-d', 'ref', '-q', 'query.faa.gz', '-o', 'gzip.tsv', '--threads', '1')
        hits('gzip.tsv', 'q1')
        run('daa-output', *base, '-a', 'matches')
        run('daa-view', 'diamond', 'view', '-a', 'matches.daa', '-o', 'view.tsv')
        hits('view.tsv', 'q1', 'ref1')
    elif mode == 'getseq-integrity':
        # Include a true terminal Y and FASTA line-wrap boundaries. Compare complete
        # ordered (title, sequence) pairs, never a substring or a raw wrapped file.
        expected = [('one ends in Y', 'Y'), ('wrapped exactly', P1[:79] + 'Y'),
                    ('beyond wrap', P2[:80] + 'Y'), ('long title retained', P1),
                    ('separate final record', P2)]
        Path('input.faa').write_text(''.join('>' + t + '\n' + v + '\n' for t, v in expected))
        run('getseq-make', 'diamond', 'makedb', '--in', 'input.faa', '-d', 'test', '--threads', '1')
        for label, args, wanted in [('all', [], expected), ('subset', ['--seq', '2', '5'], [expected[1], expected[4]])]:
            run('extract-' + label, 'diamond', 'getseq', '-d', 'test.dmnd', '-o', 'extracted.faa', *args)
            require(read_fasta('extracted.faa') == wanted, 'complete exported records differ: ' + label)
    elif mode == 'migration-boundary':
        db()
        base = ['diamond', 'blastp', '-d', 'ref', '-q', 'query.faa', '--threads', '1', '--max-target-seqs', '1']
        run('ordinary-default-output', *base, '-o', 'ordinary.tsv')
        hits('ordinary.tsv', 'q1', 'ref1')
        require(len(Path('ordinary.tsv').read_text().splitlines()) == 1, 'ordinary target limit not honored')
        for flag in ('--anchored-swipe', '--new-ext'):
            removed = run('removed-' + flag[2:], *base, flag, '-o', 'removed.tsv', fail=True)
            require('Invalid option' in removed and flag[2:] in removed, 'removed option did not fail explicitly: ' + flag)
        print('MIGRATION: remove --new-ext and --anchored-swipe; ordinary search remains supported.')
    elif mode == 'translated':
        db()
        dna = ''.join(CODONS[letter] for letter in P1)
        Path('dna.fa').write_text('>dna1\n' + dna + '\n')
        Path('dna.fastq').write_text('@dna_fastq descriptive synthetic title\n' + dna + '\n+\n' + 'I' * len(dna) + '\n')
        for filename in ['dna.fa', 'dna.fastq']:
            run('blastx-' + filename, 'diamond', 'blastx', '-d', 'ref', '-q', filename, '-o', filename + '.tsv',
                '--threads', '1', '--max-target-seqs', '1', '--outfmt', '6', 'qseqid', 'qtitle', 'sseqid')
            hits(filename + '.tsv', 'ref1')
        hits('dna.fastq.tsv', 'dna_fastq descriptive synthetic title')
        require(len(Path('dna.fastq.tsv').read_text().splitlines()) == 1, 'FASTQ qtitle newline regression')
    elif mode == 'clustering':
        fixture()
        variant = ('A' if P1[0] != 'A' else 'C') + P1[1:]
        with Path('ref.faa').open('a') as stream:
            stream.write('>variant similar nonidentical\n' + variant + '\n')
        results = []
        original = {record.splitlines()[0]: ''.join(record.splitlines()[1:]) for record in Path('ref.faa').read_text().split('>')[1:]}
        for workflow, threads, prefilter in [('linclust', 1, None), ('linclust', 4, None),
                ('cluster', 1, None), ('linclust', 1, '-1'), ('linclust', 4, '-1'),
                ('linclust', 1, '0.5'), ('linclust', 4, '0.5'),
                ('linclust', 1, '2.0'), ('linclust', 4, '2.0')]:
            stem = workflow + str(threads) + ('-k' + prefilter if prefilter else '')
            extra = ['--linclust-minichunk', '1K'] if workflow == 'linclust' else []
            if prefilter is not None:
                extra += ['--kmer-prefilter', prefilter]
            log = run(stem, 'diamond', workflow, '-d', 'ref.faa', '-o', stem + '.tsv', '--reps', stem + '.faa',
                '--threads', str(threads), '--approx-id', '90', '--member-cover', '80', '-M', '128M', *extra)
            if prefilter is not None:
                tested = [int(n) for n in re.findall(r'sequence pairs tested: (\d+)', log)]
                require(not tested if float(prefilter) < 0 else tested and max(tested) > 0,
                        'kmer filter enable/disable path not exercised')
            representatives = {record.splitlines()[0]: ''.join(record.splitlines()[1:])
                               for record in Path(stem + '.faa').read_text().split('>')[1:]}
            require(len(representatives) == 2 and all(name in original and original[name] == seq
                    for name, seq in representatives.items()), 'representatives/full FASTA titles incorrect')
            hits(stem + '.tsv', 'ref1', 'ref1_copy', 'ref2', 'variant')
            results.append(sorted(Path(stem + '.tsv').read_text().splitlines()))
        require(results[0] == results[1], 'thread-dependent linclust result')
        require(all(results[index] == results[index + 1] for index in (3, 5, 7)),
                'thread-dependent explicit kmer-prefilter result')
        count = run('countdistinct', 'diamond', 'countdistinct', '--in', 'ref.faa', '--threads', '1', '-M', '128M')
        match = re.search(r'Distinct sequences \(estimate\): ([0-9.]+)', count)
        require('Sequences: 4' in count and match and 2.9 < float(match[1]) < 3.1, 'distinct sequence count')
    elif mode == 'release229':
        # Simulate an ordinary project update on a disposable copy, never a prepared library.
        fixture()
        dbpath = 'working reference.dmnd'
        Path('first proteins.faa').write_text('metadata line before FASTA\n>first label\n' + P1 + '\n')
        Path('more proteins.faa').write_text('>second label\n' + P2 + '\n')
        run('make-named', 'diamond', 'makedb', '--in', 'first proteins.faa', '-d', dbpath, '--threads', '1')
        Path('snapshot.dmnd').write_bytes(Path(dbpath).read_bytes())
        pinned = hashlib.sha256(Path('snapshot.dmnd').read_bytes()).hexdigest()
        run('append', 'diamond', 'makedb', '--append', '--in', 'more proteins.faa', '-d', dbpath, '--threads', '1')
        run('read-appended', 'diamond', 'getseq', '-d', dbpath, '-o', 'all.faa')
        require(read_fasta('all.faa') == [('first label', P1), ('second label', P2)], 'append changed the records')
        run('snapshot-read', 'diamond', 'getseq', '-d', 'snapshot.dmnd', '-o', 'snapshot.faa')
        require(read_fasta('snapshot.faa') == [('first label', P1)], 'snapshot export differs')
        require(hashlib.sha256(Path('snapshot.dmnd').read_bytes()).hexdigest() == pinned, 'snapshot changed')
        require(not Path(dbpath + '.append_backup').exists(), 'successful append left its backup')
        run('search-appended', 'diamond', 'blastp', '-d', dbpath, '-q', 'more proteins.faa', '-o', 'new hits.tsv',
            '--threads', '1', '--outfmt', '6', 'qseqid', 'sseqid')
        require('second\tsecond' in Path('new hits.tsv').read_text(), 'appended record is not searchable')
    elif mode == 'cluster-recovery':
        fixture()
        args = ['diamond', 'linclust', '-d', 'ref.faa', '--threads', '1', '--approx-id', '90', '-M', '128M']
        run('uninterrupted', *args, '-o', 'control.tsv')
        Path('checkpoint').mkdir()
        partial = [*args, '--parallel-tmpdir', 'checkpoint', '-o', 'resumed.tsv']
        run('single-step', *partial, '--single-step')
        state = Path('checkpoint/diamond-tmp-2.2.9')
        require((state / 'args').is_file() and not Path('resumed.tsv').exists(), 'expected incomplete checkpoint')
        (state / 'stop').touch(exist_ok=False)
        log = run('stopped', *partial)
        require('Stop file' in log and not Path('resumed.tsv').exists(), 'controlled stop was ignored')
        run('recover', 'diamond', 'recover', '--parallel-tmpdir', 'checkpoint')
        require(not (state / 'stop').exists(), 'recovery did not clear stop')
        run('continue', *partial)
        wanted = sorted(Path('control.tsv').read_text().splitlines())
        require(wanted and sorted(Path('resumed.tsv').read_text().splitlines()) == wanted, 'recovered memberships differ')
        empty = Path('unused-state'); empty.mkdir()
        bad = run('no-clustering-checkpoint', 'diamond', 'recover', '--parallel-tmpdir', str(empty), fail=True)
        require('args' in bad, 'absent checkpoint not diagnosed')
    elif mode == 'self':
        db()
        run('self', 'diamond', 'blastp', '-d', 'ref', '--self', '-o', 'self.tsv', '--threads', '1',
            '--max-target-seqs', '1', '--outfmt', '6', 'qseqid', 'sseqid')
        hits('self.tsv', 'ref1', 'ref1_copy')
    elif mode in ('taxonomy', 'resources'):
        recipe = resource_fixture()
        root = Path('installed').absolute(); root.mkdir(mode=0o755)
        argv = ['diamond-db', 'install', '--recipe', 'recipe.json', '--db-root', str(root),
                '--source-dir', 'source', '--rights-reviewed', '--reserve-gb', '0']
        plan = json.loads(run('dry-run', *argv, '--dry-run'))
        require(not plan['network'] and not list(root.iterdir()), 'dry-run side effect')
        run('install', *argv)
        leaf = root / 'synthetic--1'
        verify = ['diamond-db', 'verify', '--db-root', str(root), '--id', 'synthetic--1']
        run('verify', *verify)
        if mode == 'taxonomy':
            Path('query.faa').write_text(f'>query\n{P1}\n')
            run('taxonomy', 'diamond', 'blastp', '-d', str(leaf / 'reference.dmnd'), '-q', 'query.faa', '-o', 'taxonomy.tsv',
                '--taxdump', str(leaf), '--taxonlist', '42', '--threads', '1', '--outfmt', '6', 'qseqid', 'sseqid', 'staxids', 'sscinames')
            hits('taxonomy.tsv', 'SYNTH001.1', '42', 'Synthetic fixture')
        else:
            before = (leaf / 'manifest.json').read_bytes()
            require('already complete:' in run('idempotent', *argv), 'idempotence')
            require(before == (leaf / 'manifest.json').read_bytes(), 'manifest changed')
            root.chmod(0o777)
            require('group/world writable' in run('unsafe-root', *argv, fail=True), 'unsafe root accepted')
            root.chmod(0o755)
            (leaf / 'reference.dmnd').chmod(0o666)
            require('permission drift' in run('bad-mode', *verify, fail=True), 'permission drift accepted')
            (leaf / 'reference.dmnd').chmod(0o644)
            (leaf / 'extra').touch()
            require('unexpected' in run('extra-file', *verify, fail=True), 'extra files accepted')
            (leaf / 'extra').unlink()
            good_db = (leaf / 'reference.dmnd').read_bytes()
            (leaf / 'reference.dmnd').write_bytes(b'corrupt')
            require('checksum/size mismatch' in run('corruption', *verify, fail=True), 'corruption accepted')
            run('no-overwrite', *argv, fail=True)
            recipe['version'] = '2'; Path('recipe2.json').write_text(json.dumps(recipe))
            other = argv.copy(); other[other.index('--recipe') + 1] = 'recipe2.json'
            require('checksum/size mismatch' in run('reject-new-beside-corrupt', *other, fail=True), 'bad sibling ignored')
            require(not (root / 'synthetic--2').exists(), 'new member beside bad sibling')
            (leaf / 'reference.dmnd').write_bytes(good_db)
            run('prior-member-restored', *verify)
            (root / '.install.lock').mkdir(mode=0o700)
            require('lock exists' in run('lock', *other, fail=True), 'lock bypass')
            (root / '.install.lock').rmdir()
            recipe['files'][0]['sha256'] = '0' * 64
            Path('recipe2.json').write_text(json.dumps(recipe))
            require('source checksum/size mismatch' in run('bad-checksum', *other, fail=True), 'bad checksum accepted')
            require(not (root / 'synthetic--2').exists(), 'partial member exposed')
            recipe['id'] = '../escape'; Path('recipe2.json').write_text(json.dumps(recipe))
            require('unsafe' in run('bad-ID', *other, fail=True), 'unsafe ID accepted')
            require(not (root / '.install.lock').exists(), 'lock leaked')
            require(not list(root.glob('.*.stage-*')), 'staging leaked')
            older = root / '.prior.stage-saved'
            older.mkdir()
            (older / 'sentinel').write_text('retain')
            clean_recipe = json.loads(Path('recipe.json').read_text())
            clean_recipe['version'] = '3'
            Path('recipe2.json').write_text(json.dumps(clean_recipe))
            shim = Path('fail-bin'); shim.mkdir()
            # A symlink to a shipped executable also works on a noexec /tmp.
            # /bin/sh cannot open "makedb" as a script in this fresh stage.
            (shim / 'diamond').symlink_to('/bin/sh')
            diagnostic = run('child-error-cleanup', 'env', 'PATH=' + str(shim.resolve()) + ':' + os.environ['PATH'],
                             *other, fail=True)
            require(LAST_COMMAND[2] == 2 and 'stage=makedb exit=2' in diagnostic
                    and 'makedb' in diagnostic, 'installer masked the child failure')
            require(not (root / '.install.lock').exists() and not (root / 'synthetic--3').exists()
                    and set(root.glob('.*.stage-*')) == {older}, 'failed install leaked or removed the wrong stage')
            require((older / 'sentinel').read_text() == 'retain' and (leaf / 'manifest.json').read_bytes() == before,
                    'previous member or private recovery data changed')
            run('retry-after-failed-child', *other)
            require('already complete:' in run('repeat-recovered-install', *other), 'recovered install not idempotent')
    else:
        raise ValueError('unknown mode: ' + mode)
    print('diamond-smoke: stage=' + mode + ' PASS')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='taf-diamond-', dir='/tmp') as scratch:
        os.chdir(scratch)
        try:
            main(sys.argv[1])
        except (ValueError, OSError, KeyError, IndexError) as error:
            print('diamond-smoke: stage=' + (sys.argv[1] if len(sys.argv) > 1 else 'usage') + ' exit=1: ' + str(error), file=sys.stderr)
            sys.exit(1)
