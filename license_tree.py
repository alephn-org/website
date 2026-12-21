"""Render three compact binary decision trees. Static links point to the terms."""
from html import escape as e

# The first child always answers No and the second Yes. Each question is split
# into short lines for its diamond. The accessible text keeps normal spacing.
trees = {
    'Software': (
        'Can others ship|modified versions with|closed source?',
        ('Must the whole|covered program|stay open?',
         ('Should users|be able to swap|the library?', 'MPL-2.0', 'LGPL-3.0-only'),
         ('Offer source to|remote users of|modifications?', 'GPL-3.0-only', 'AGPL-3.0-only')),
        ('Do you want|an explicit|patent grant?',
         ('Add an explicit|non-endorsement|clause?', 'MIT', 'BSD-3-Clause'),
         ('Require AI|research rights|in return?', 'Apache-2.0', 'ARL-1.0'))),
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
    'MPL-2.0': ('MPL', '2.0'),
    'LGPL-3.0-only': ('LGPL', '3.0 only'),
    'GPL-3.0-only': ('GPL', '3.0 only'),
    'AGPL-3.0-only': ('AGPL', '3.0 only'),
    'MIT': ('MIT', 'Keep notices'),
    'BSD-3-Clause': ('BSD', '3-Clause'),
    'Apache-2.0': ('Apache', '2.0'),
    'ARL-1.0': ('ARL', '1.0 †'),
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
    'Software': '† ARL 1.0 is source-available and has no OSI approval. Eligibility depends on how general-purpose AI providers and certain affiliates treat research, competition and capability transparency.',
    'Design': 'For artwork and illustrations, follow No at both the hardware and typeface questions. Check rights in any third-party assets.',
    'Data': 'Database rights and rights in individual records can differ. Check both before publishing.',
}
examples = {'AGPL-3.0-only': 'A provider modifies your program and lets people interact with it remotely. Section 13 '
                  'requires a prominent offer of the modified version’s Corresponding Source to those users, '
                  'free of charge.',
 'ARL-1.0': 'You want developers to be able to ship closed products, with eligibility rules for '
            'general-purpose AI providers and certain affiliates. Check sections 3–6 for evaluation, '
            'distillation, competition, capability disclosure and exceptions. Section 2 includes a patent '
            'grant. ARL is source-available and has no OSI approval.',
 'Apache-2.0': 'You publish a library with several contributors. Section 3 covers certain contributor patent '
               'claims. Distributors must mark changed files and preserve applicable notices.',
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

    tabs=[]
    panels=[]
    for title,root in trees.items():
        slug=title.lower()
        on=title=='Software'
        tabs.append(f'<button type="button" data-material="{slug}" aria-controls="flow-{slug}" aria-pressed="{str(on).lower()}">{title}</button>')
        hide='' if on else ' hidden'
        panels.append(f'<section class="flow-panel" id="flow-{slug}" aria-label="{title} license decisions"{hide}>'
                      f'<div class="flow-plot">{branch(root,slug+"-root")}</div>'
                      f'<p class="flow-note">{e(notes[title])}</p></section>')
    assert seen==set(labels)==set(examples)
    return (f'<div class="flow-bar"><div role="group" aria-label="What are you licensing?" class="materials">{"".join(tabs)}</div>'
            '<button id="resetPath" type="button" disabled>Reset path</button></div>'
            '<div id="families">'+''.join(panels)+'</div>'
            '<div role="status" class="path-status" id="pathStatus"></div>')
