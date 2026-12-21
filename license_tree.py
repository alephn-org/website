"""Render three compact binary decision trees. Static links point to the terms."""
from html import escape as e

# No is the first branch, Yes the second. Multiple licenses can share an answer.
software = {
    1: ('Would you mind if someone modified your code and sold it without sharing the source?', 2, 6),
    2: ('Would you refuse to license your code to AI providers that ban testing or distillation, or secretly downgrade their models?', 3, 'ARL-1.0'),
    3: ('Should contributors grant patent rights that users can lose if they bring a patent suit over your code?', 4, 'Apache-2.0'),
    4: ('Want to explicitly stop others from using your name to promote their products without permission?', 5, 'BSD-3-Clause'),
    5: ('Are you happy for others to reuse your code without keeping your copyright notice?', ('MIT', 'ISC'), ('0BSD', 'MIT-0')),
    6: ('Would you let a closed-source app use your library if the library’s source stays available?', 8, 7),
    7: ('Should developers share the files you licensed, while keeping their own separate files private?', 'LGPL-3.0-only', 'MPL-2.0'),
    8: ('Do you want rules for people who sell access to your software without distributing copies?', ('GPL-3.0-only', 'GPL-2.0-only'), 9),
    9: ('If a host modifies your program, is it enough to offer the modified source to its users?', 10, 'AGPL-3.0-only'),
    10: ('Would you limit production use for a few years, then switch to an open source license?', 'SSPL-1.0', 'BUSL-1.1'),
}
trees = {
    'Software': 1,
    'Design': (
        'Are you sharing|a hardware design?',
        ('Is this a|typeface?',
         ('Must shared|adaptations stay|open?', 'CC-BY-4.0', 'CC-BY-SA-4.0'),
         'OFL-1.1'),
        ('Share changes|to covered design|files?',
         'CERN-OHL-P-2.0',
         ('Require source|for the wider|design?', 'CERN-OHL-W-2.0', 'CERN-OHL-S-2.0'))),
    'Data': (
        'Do you want to|require attribution?',
        ('Are you dedicating|a database to the|public domain?', 'CC0-1.0', 'PDDL-1.0'),
        ('Share adapted|databases used|publicly?', 'ODC-By-1.0', 'ODbL-1.0')),
}

# Exact identifiers remain available in the detail dialog, comparison and CSV.
labels = {
    'MPL-2.0': ('MPL 2.0', 'Covered files'),
    'ISC': ('ISC', 'Keep notices'),
    '0BSD': ('0BSD', 'No notice duty'),
    'MIT-0': ('MIT-0', 'No notice duty'),
    'GPL-2.0-only': ('GPL 2.0', 'only · Check compatibility'),
    'SSPL-1.0': ('SSPL 1.0 †', 'Share the full service source'),
    'BUSL-1.1': ('BUSL 1.1 †', 'Change license within 4 years'),
    'LGPL-3.0-only': ('LGPL 3.0', 'only · Replaceable library'),
    'GPL-3.0-only': ('GPL 3.0', 'only'),
    'AGPL-3.0-only': ('AGPL 3.0', 'only · Offer source to remote users'),
    'MIT': ('MIT', 'Keep notices'),
    'BSD-3-Clause': ('BSD 3-Clause', 'Explicit non-endorsement clause'),
    'Apache-2.0': ('Apache 2.0', 'Patent grant'),
    'ARL-1.0': ('ARL 1.0 †', 'AI reciprocity · Source-available'),
    'CC-BY-4.0': ('CC BY', '4.0'),
    'CC-BY-SA-4.0': ('CC BY-SA', '4.0'),
    'OFL-1.1': ('OFL', '1.1'),
    'CERN-OHL-P-2.0': ('CERN OHL-P', '2.0'),
    'CERN-OHL-W-2.0': ('CERN OHL-W', '2.0'),
    'CERN-OHL-S-2.0': ('CERN OHL-S', '2.0'),
    'CC0-1.0': ('CC0', '1.0'),
    'PDDL-1.0': ('PDDL', '1.0'),
    'ODC-By-1.0': ('ODC-By', '1.0'),
    'ODbL-1.0': ('ODbL', '1.0'),
}
notes = {
    'Software': '† ARL 1.0, BUSL 1.1 and SSPL 1.0 are source-available and have no OSI approval. GPL and AGPL allow commercial use. SSPL allows paid hosting if its service source requirements are met. Check the terms of any code you already use.',
    'Design': 'For artwork and illustrations, follow No at both the hardware and typeface questions. Check rights in any third-party assets.',
    'Data': 'Database rights and rights in individual records can differ. Check both before publishing.',
}
examples = {
 '0BSD': 'You want a short utility to be copied without a notice requirement. No express patent grant is included.',
 'MIT-0': 'You prefer the MIT wording without a notice condition, for instance for sample code. Check third-party rights separately.',
 'ISC': 'You want a short permissive license. Keep the copyright and permission notices in all copies.',
 'GPL-2.0-only': 'Check this version when combining with GPL-2.0-only code. GPL-3.0-only is generally incompatible with GPL-2.0-only. Verify the actual permissions and any exceptions. Running on Linux alone does not determine your license.',
 'BUSL-1.1': 'You want to limit production use for a few years before switching licenses. Set the Additional Use Grant, Change Date and qualifying Change License for each version. The change takes effect no later than four years after first public distribution under BUSL. BUSL differs from the Boost Software License (BSL-1.0).',
 'SSPL-1.0': 'Consider this if you want service providers to release the Service Source Code under SSPL even for an unmodified program. Section 13 includes software used for hosting, management, monitoring and backups. A compliant service may still charge users.',
 'AGPL-3.0-only': 'A provider modifies your program and lets people interact with it remotely. Section 13 '
                  'requires a prominent offer of the modified version’s Corresponding Source to those users, '
                  'free of charge. A patch alone is insufficient. The service can still charge for access.',
 'ARL-1.0': 'You publish a library and want to allow proprietary products. Imagine a general-purpose AI provider uses your library but bans others from training a competing model on lawfully accessed outputs. Under ARL, that ban can affect the provider’s eligibility across the entity. Check §§3–6 for protected activities, materially misleading cuts to advertised capabilities, exceptions and affiliates, and §8 for transitions. Section 2 includes a limited patent grant. ARL is source-available and has no OSI approval.',
 'Apache-2.0': 'You publish a library with several contributors. Section 3 covers certain contributor patent '
               'claims. If a recipient brings a qualifying patent suit over the work or a contribution incorporated in it, the patent licenses for that work terminate. The copyright license is separate. Retain applicable notices and mark changes.',
 'BSD-3-Clause': 'You allow commercial reuse and want to require permission before anyone uses the names of '
                 'the copyright holder or contributors to endorse a derived product. MIT does not grant '
                 'endorsement rights either.',
 'CC-BY-4.0': 'A publisher can sell a translation under different terms with attribution, a license '
              'reference and a record of changes.',
 'CC-BY-SA-4.0': 'A publisher sharing an adaptation must also meet the ShareAlike requirement. Check the '
                 'permitted adapter licenses.',
 'CC0-1.0': 'You want people to reuse the rights you control without an attribution requirement. CC0 '
            'includes a fallback license where a waiver cannot take effect.',
 'CERN-OHL-P-2.0': 'You allow a manufacturer to keep a revised design private. It must still meet notice and '
                   'modification requirements.',
 'CERN-OHL-S-2.0': 'You want recipients of a product to have the source needed to make it. Check how the '
                   'license treats Available Components.',
 'CERN-OHL-W-2.0': 'You want changes to a covered circuit design shared when products are supplied, while '
                   'independent external designs can remain separate. Check the interface conditions.',
 'GPL-3.0-only': 'A vendor ships a binary of a covered program. It must provide Corresponding Source through '
                 'a permitted route. Running a hosted service alone does not trigger this requirement.',
 'LGPL-3.0-only': 'A proprietary app links to your library. When distributing the combined work, the vendor '
                  'must meet the library source and notice duties and let users relink or use a compatible '
                  'replacement.',
 'MIT': 'You publish a small utility. Others can ship it in a paid app if they keep the copyright and '
        'permission notices. MIT has no express patent grant.',
 'MPL-2.0': 'A vendor changes a covered file and ships an executable. It must make the covered source '
            'available. Separate files in the larger product can stay proprietary. Choose this route when '
            'you want file-level sharing.',
 'ODC-By-1.0': 'You want people to credit the database when they use it publicly. Check the rights in '
               'individual records separately.',
 'ODbL-1.0': 'Someone publicly uses an adapted database. Check the share-alike and access duties, including '
             'those for a work produced from a derivative database.',
 'OFL-1.1': 'A designer can bundle the font with software. Check Reserved Font Names and the restriction on '
            'selling the font by itself. Documents using the font can have their own terms.',
 'PDDL-1.0': 'You control rights in a database and want to dedicate those rights to the public domain where '
             'possible. Check separate rights in the contents.'}

def count(node):
    return 1 if isinstance(node,str) else count(node[1])+count(node[2])

def render(catalog):
    rows={row['id']:row for row in catalog}
    seen=set()
    def branch(node, path):
        if isinstance(node,str):
            assert node not in seen
            seen.add(node)
            item=rows[node]
            assert item['status'] not in ('Legacy','Retired','Superseded','Project-specific')
            name,version=labels[node]
            return (f'<a class="leaf" data-id="{e(node)}" data-example="{e(examples[node])}" '
                    f'href="{e(item["url"])}" aria-label="{e(node)}, {e(item["name"])}" title="{e(item["name"])}">'
                    f'<strong>{e(name)}</strong><small>{e(version)}</small></a>')
        question,no,yes=node
        lines=' '.join(f'<span>{e(part)}</span>' for part in question.split('|'))
        content=[f'<div class="decision-point split-{count(no)}-{count(yes)}"><div class="question" id="{path}">{lines}</div>']
        for answer,child in [('No',no),('Yes',yes)]:
            token=path+'-'+answer.lower()
            content.append(f'<div class="choice {answer.lower()}"><button class="answer" type="button" aria-describedby="{path}" aria-pressed="false">{answer}</button>{branch(child,token)}</div>')
        return ''.join(content)+'</div>'

    def software_node(n):
        question,no,yes=software[n]
        path='software-q'+str(n)
        typ='root' if n==1 else 'fork' if n==6 else 'pair' if n in (5,7,10) else 'step'
        items=[f'<div class="decision-point sw-{typ}" data-question="{n}"><div class="question" id="{path}"><b>Q{n}</b><span>{e(question)}</span></div>']
        # Present an immediate result before the next question in each column.
        for answer,value in ([('No',no),('Yes',yes)] if n in (1,8) else [('Yes',yes),('No',no)]):
            label=answer
            if n==1:
                label='No · Allow closed versions' if answer=='No' else 'Yes · Require source'
            target='q'+str(value) if isinstance(value,int) else 'result'
            items.append(f'<div class="choice {answer.lower()} sw-{target}"><button class="answer" type="button" aria-pressed="false" aria-describedby="{path}">{label}</button>')
            if isinstance(value,int):
                items.append(software_node(value))
            else:
                for lid in (value if isinstance(value,tuple) else (value,)):
                    items.append(branch(lid,path))
            items.append('</div>')
        return ''.join(items)+'</div>'

    tabs=[]
    panels=[]
    for title,root in trees.items():
        slug=title.lower()
        on=title=='Software'
        tabs.append(f'<button type="button" data-material="{slug}" aria-controls="flow-{slug}" aria-pressed="{str(on).lower()}">{title}</button>')
        hide='' if on else ' hidden'
        chart=software_node(root) if on else branch(root,slug+"-root")
        intro=('<p class="software-intro">You’re about to publish your code. Follow the answers that fit your project. '
               'Pick a license to see an example, or use <b>+</b> to compare.</p>') if on else ''
        panels.append(f'<section class="flow-panel" id="flow-{slug}" aria-label="{title} license decisions"{hide}>'
                      f'{intro}<div class="flow-plot">{chart}</div>'
                      f'<p class="flow-note">{e(notes[title])}</p></section>')
    assert seen==set(labels)==set(examples)
    return (f'<div class="flow-bar"><div role="group" aria-label="What are you licensing?" class="materials">{"".join(tabs)}</div>'
            '<button id="resetPath" type="button" disabled>Reset path</button></div>'
            '<div id="families">'+''.join(panels)+'</div>'
            '<div role="status" class="path-status" id="pathStatus"></div>')
