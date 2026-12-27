import ast

code = open('backend/app/api/v1/endpoints/literature.py', encoding='utf-8').read()
m = ast.parse(code)
for n in m.body:
    if isinstance(n, ast.Assign):
        for t in n.targets:
            if getattr(t, 'id', None) == 'PAPERS_DATA':
                papers = ast.literal_eval(n.value)
                print(f"Total papers in literature.py: {len(papers)}")
                for p in papers:
                    print(f"{p['id']}: '{p['title']}' ({p.get('year')}) | {p.get('category')} | Key={p.get('is_key_paper')}")
                    print(f"   Main work: {p.get('main_work')}")
                    print(f"   Relevance: {p.get('relevance')}")
                    print(f"   Limitation: {p.get('limitation')}")
                    print(f"   How we go beyond: {p.get('how_we_go_beyond')}")
                    print()
