import re
A="font-family: 'Anybody', system-ui, sans-serif;"
LINKS=[("Work","Work.dc.html"),("Projects","Projects.dc.html"),("Now","Now.dc.html"),("About","About.dc.html"),("LinkedIn","https://www.linkedin.com/in/leninmodino/")]
def nav(current, ink, dotc, cur_color):
    mark=(f'<a href="Main.dc.html" aria-label="Lenin Modino, home" style="display: flex; align-items: center; min-height: 44px; color: {ink}; text-decoration: none;">'
          f'<span style="display: flex; align-items: baseline; {A} font-weight: 800; font-stretch: 80%; font-size: 30px; line-height: 1;">leninmodino'
          f'<span style="display: inline-block; width: 7px; height: 7px; margin-left: 2px; border-radius: 50%; background: {dotc};"></span></span></a>')
    items=[]
    for label,href in LINKS:
        here = label==current
        extra = f' aria-current="page"' if here else ''
        color = f' color: {cur_color};' if here else ''
        items.append(f'      <a href="{href}"{extra} style="display: grid; place-items: center; min-height: 44px; padding: 0 14px; {A} font-weight: 700; font-size: 17px; text-decoration: none;{color}">{label}</a>')
    return ('  <header style="max-width: 1280px; margin: 0 auto; padding: 20px clamp(20px, 4vw, 64px); display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;">\n'
            f'    {mark}\n    <nav aria-label="Main" style="display: flex; flex-wrap: wrap; gap: 4px;">\n' + "\n".join(items) + '\n    </nav>\n  </header>')
def swap(s, current, ink, dotc, cur):
    s2,n=re.subn(r'  <header .*?</header>', lambda m: nav(current, ink, dotc, cur), s, count=1, flags=re.S)
    assert n==1; return s2
