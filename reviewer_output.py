"""Local reviewer presentation and private generated directories; stdlib only."""
from __future__ import annotations

import html
import json
from pathlib import Path
import tempfile

from triadicbrain.assurance.canonical import require_existing_root, require_new_root
from triadicbrain.assurance.web import render_html_view


def scratch_parent(parent=None):
    # Only the OS-selected scratch location is resolved. Caller-supplied paths
    # must pass custody's unchanged ancestor checks as supplied.
    selected = (Path(tempfile.gettempdir()).resolve(strict=True)
                if parent is None else Path(parent).absolute())
    return require_existing_root(selected)


def private_output(path):
    path = Path(path).absolute()
    if path.exists():
        raise FileExistsError(path)
    path = require_new_root(path)
    path.mkdir(mode=0o700)
    return require_existing_root(path)


def review_questions(verified, originals, decisions):
    """Escaped text/relative links, derived by callers from existing records."""
    sections = []
    for heading, rows in (
        ("What did the software verify?", verified),
        ("Where is the original evidence?", originals),
        ("What still needs a person's decision?", decisions),
    ):
        items = []
        for text, target in rows:
            label = html.escape(str(text))
            if target is not None:
                # Links are generated local members, never supplied input URLs.
                parts = Path(target).parts
                if (not parts or Path(target).is_absolute() or ".." in parts
                        or ":" in target or "\\" in target):
                    raise ValueError("review link must be a local relative member")
                label = f'<a href="{html.escape(target, quote=True)}">{label}</a>'
            items.append(f"<li>{label}</li>")
        sections.append('<section style="background:white;border:1px solid #bcc;padding:1rem;min-width:0;overflow-wrap:anywhere">'
                        f"<h2>{heading}</h2><ul>{''.join(items)}</ul></section>")
    return ('<section aria-label="Review at a glance"><div style="display:grid;'
            'grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem">'
            + ''.join(sections) + '</div><p><strong>A valid hash identifies bytes; it does not establish '
            'source truth, completeness, or authority.</strong></p></section>')


def fit_local_report(report):
    """Keep long status labels and byte identities readable on narrow screens."""
    if '</head>' not in report:
        raise ValueError('Expected report head missing')
    return report.replace('</head>',
        '<style>header,main,nav{overflow-wrap:anywhere}</style></head>', 1)


def offline_navigation(report):
    """Adapt the public renderer's navigation for sibling exported files."""
    before, marker, rest = report.partition('<nav aria-label="Evidence views">')
    _, end, after = rest.partition('</nav>')
    if not marker or not end:
        raise ValueError('Expected report navigation missing')
    return fit_local_report(before + marker + '<a href="review.html">Review overview</a> '
            '<a href="summary.json">Summary and verification receipts</a> '
            '<a href="practitioner.json">Practitioner records</a></nav>' + after)


def retained_transaction_page(view, *, member_prefix, snapshot_name, scripted_actor,
                              injected_finding_ids=()):
    """Present an existing public transaction view without executing or deciding.

    The caller identifies its own scripted fixture actor/findings. An unfamiliar
    declared actor must never be promoted to authenticated human acceptance.
    """
    esc = html.escape
    pretty = lambda value: esc(json.dumps(value, ensure_ascii=False, indent=2))
    decision = view['human_decision']
    recorded = bool(decision.get('decision_id'))
    if not recorded:
        decision_label = 'PENDING: no human decision recorded.'
    elif decision.get('actor_id') == scripted_actor:
        decision_label = ('SCRIPTED: recorded fixture disposition ' + decision['decision']
                          + '. No actual human acceptance.')
    else:
        decision_label = ('RECORDED: declared actor disposition ' + decision['decision']
                          + '. Human origin and authority are not independently established.')
    decision_target = member_prefix + '/review/human_decision.json' if recorded else None
    verification = view['verification']
    checks = [(f"Package verification: {verification['result']}; "
               f"reason: {verification.get('reason_code', 'retained directory and ZIP verified')}. "
               'This does not establish source truth or human approval.', snapshot_name),
              ('Exact deterministic control results, including unexecuted procedures',
               member_prefix + '/review/control_results.jsonl')]
    originals = [('Original supplied source bytes', member_prefix + '/quarantine/source.bin'),
                 ('Original captured candidate bytes', member_prefix + '/quarantine/candidate.bin'),
                 ('Retained prompt, settings and source identities', member_prefix + '/transaction.json'),
                 ('Original custody events', member_prefix + '/custody_events.jsonl')]
    decisions = [(decision_label, decision_target),
                 ('A person must assess source truth, sufficiency and whether to act. '
                  'Reopening this page records no decision and invokes no model.', None)]
    overview = review_questions(checks, originals, decisions)
    evidence = ['<section id="original-evidence"><h2>Original transaction inputs</h2>',
                '<p>Untrusted retained text, escaped for display. Exact byte links above preserve '
                'the originals; the normalized projection is separate in the snapshot.</p>']
    for key, label in (('original_source', 'Original supplied source'),
                       ('candidate', 'Original captured candidate')):
        item = view['raw_evidence'][key]
        text = item['utf8_text'] if item['utf8_status'] == 'EXACT_UTF8_DECODE' else (
            'Not UTF-8; inspect the exact byte link or base64 envelope in the snapshot.')
        evidence.append(f'<h3>{label}</h3><p>{item["bytes"]} bytes; SHA-256 '
                        f'<code>{esc(item["sha256"])}</code></p><pre>{esc(text)}</pre>')
    evidence.append('</section><section id="human-decision"><h2>Separate decision record</h2>'
                    f'<p>{esc(decision_label)}</p><pre>{pretty(decision)}</pre></section>')
    evidence.append('<section id="retained-findings"><h2>Retained findings and decision context</h2>')
    if not view['findings']:
        evidence.append('<p>No finding was recorded. This is not a source-truth conclusion.</p>')
    for finding in view['findings']:
        finding_id = finding['finding_id']
        evidence.append(f'<article><h3>{esc(finding_id)}: {esc(finding["status"])}</h3>'
                        f'<p>{esc(finding["summary"])}</p>')
        if finding_id in injected_finding_ids:
            evidence.append('<p>Harness origin: INJECTED_SYNTHETIC_ADVISORY_NOT_AI_DISCOVERED. '
                            'The original finding origin remains unchanged in the record below.</p>')
        if not finding['evidence_refs']:
            evidence.append('<p>No specific source citation was recorded (evidence_refs=[]). '
                            'Transaction inputs are available for inspection, not asserted as proof of this finding.</p>')
        evidence.append(f'<p>Separate decision: {esc(decision_label)}</p>'
                        '<p><a href="#original-evidence">Inspect original transaction inputs</a> · '
                        '<a href="#human-decision">Inspect separate decision record</a></p>'
                        f'<pre>{pretty(finding)}</pre></article>')
    evidence.append('</section>')
    report = offline_navigation(render_html_view('transaction', view).decode('utf-8'))
    return report.replace('<main>', '<main>' + overview + ''.join(evidence), 1)
