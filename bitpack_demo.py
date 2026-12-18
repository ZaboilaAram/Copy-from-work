# -*- coding: utf-8 -*-
"""Bitpack 95 - an automatic tour for a video (YouTube).

Starts Bitpack, logs in to the desktop (w95dist) by itself, and walks through Bitpack with captions: the desktop,
Start and Search, then one chapter for every family of tools - Office, SQL and data, documents and PDF, graphics,
network and system, programming, everyday tools - each tool opened and used a little (a query typed and run, a
drawing made, a PDF opened, code written), then Bitpack Mail and the Ticket System, Help and Close Program - with
an intro and an outro. The mouse moves by itself and the text is typed letter by letter. You only record the screen.

    python bitpack_demo.py                 the tour (in the Bitpack folder)
    python bitpack_demo.py --preview       only the intro, a caption and the outro (to see how they look)
    python bitpack_demo.py --speed 1.3     slower (0.8 = faster)
    python bitpack_demo.py --countdown 8   8 seconds before it starts (time to start the recording)
    python bitpack_demo.py --keep          keep what the tour made (tickets, messages) in the database
    python bitpack_demo.py --restore       put the database back as it was before the last tour
    python bitpack_demo.py --only sql,pdf  only these chapters (desktop, start, nodeps, office, sql, pdf,
                                           graphics, network, code, utilities, mail, ticket, reply, rating,
                                           find, help)
    python bitpack_demo.py --inspect sqlmanagerVARIABLE,pdfeditorVARvar
                                           opens these tools and writes what is in their windows (buttons,
                                           menus, fields) to bitpack_demo_inspect.txt - to tune the tour

The database is copied before the tour (Config/dbo_bitpack_before_demo.db) and put back after it, unless --keep.
Nothing in Bitpack.py is changed. The texts of the captions are at the top of this file: change them as you like.
Standard library only (tkinter); what it did is written in bitpack_demo_log.txt.
"""
import gc
import os
import shutil
import sqlite3
import sys
import time
import traceback
import tkinter as tk

# ════════════════════════════════════════ what the tour says (change freely) ════════════════════════════════════
TITLE = "Bitpack 95"
TAGLINE = "A whole retro office, written in Python and tkinter"
CREDITS = "Made by Tudor Marmureanu"
OUTRO_LINES = (CREDITS, "Written in Python, with tkinter and SQLite.", "Thanks for watching.")

# The slide after the intro: what Bitpack does without (each line: what it does without, then the example)
ROBUST_TITLE = "Made for broken computers"
ROBUST_INTRO = "Bitpack is built to run where Windows itself is damaged, locked down or offline."
ROBUST_LINES = (
    ("No Windows programs", "ping, ipconfig, tracert and netstat are rewritten in Python - no ping.exe needed."),
    ("No Windows DLLs, no registry", "the tools ask Python, not Windows, for the system facts."),
    ("No Windows dialogs", "message boxes, Open / Save and the color picker are drawn by Bitpack itself."),
    ("No Explorer", "its own desktop, Start menu and taskbar, as in Windows 95."),
    ("No administrator, no installer", "one folder and one SQLite file: copy it and it runs."),
    ("No internet", "everything works offline."),
)
# The chapter that shows it: commands typed in the Command Prompt of Bitpack Desktop
NODEPS_COMMANDS = ("ver", "ipconfig", "ping 127.0.0.1")
LOGIN_ACCOUNT = "1998"                                   # the account of the desktop (var_value of w95dist)

CHAPTERS = {
    "nodeps": ("Without Windows programs", "These commands are Bitpack's own, written in Python: no ipconfig.exe, "
                                          "no ping.exe."),
    "desktop": ("The desktop", "A Windows 95 desktop: icons, a taskbar, shortcuts and pinned programs - all tkinter."),
    "start": ("Start and Search", "More than a hundred tools in Start > Programs, and one search box for everything."),
    "mail": ("Bitpack Mail", "Write to the support like in any mail client: the address completes from Contacts."),
    "ticket": ("Ticket System", "The e-mail became a ticket by itself. Its stream, its flow and its timeline."),
    "reply": ("Answering and closing", "A reply goes back to the requester's mailbox; then the ticket is resolved."),
    "rating": ("Rating the help", "The requester gets a Windows 95 card: one click from 1 to 5."),
    "find": ("Find", "One search through every folder of the mailbox."),
    "office": ("Office", "A word processor, a spreadsheet, notes and a calendar - in the Windows 95 style."),
    "sql": ("SQL and data", "Bitpack keeps everything in one SQLite file - and has its own tools to look inside."),
    "pdf": ("Documents and PDF", "Open, read and edit PDF and Office files without leaving Bitpack."),
    "graphics": ("Graphics", "Paint, pixel art, diagrams and a whiteboard - drawn with the mouse."),
    "network": ("Network and system", "Maps of the network, the disks and the processes, live."),
    "code": ("Programming", "An editor for Python, regular expressions, an API client and more."),
    "utilities": ("Everyday tools", "Calculators, converters, a color picker and the clipboard history."),
    "help": ("Help and Close Program", "F1 opens the guide of any tool; Close Program ends a stuck one."),
}
MAIL = {"to": "sup", "subject": "The printer on floor 2 is offline",
        "body": "Hello,\nthe printer on floor 2 shows 'offline' since this morning.\nCan you take a look?\nThanks!"}
REPLY = "We restarted the print server. Please try again and tell us if it prints."
RATING = (5, "Fast and friendly, thank you!")
FIND = "printer"
TOOL_SECONDS = 4.0                                         # how long a tool stays when it is only shown

# What every chapter opens and what it does in it. A tool that is not in this Bitpack is skipped.
#   ("type", text)            types into the biggest text field
#   ("sql", query)            types a query into the biggest text field, then presses Run / Execute (or F5)
#   ("click", "run|start")    presses the first button whose text matches (regular expression, any case)
#   ("menu", "open")          chooses the first menu command that matches
#   ("open", "pdf")           opens the sample file of this kind (pdf, png, csv, txt, db) with Open
#   ("draw", "star")          draws with the mouse on the biggest canvas (star, wave, house, spiral)
#   ("keys", "<F5>")          presses keys
#   ("wait", 2)               waits
TOUR = {
    "office": [
        ("MO95VAR", [("type", "Bitpack Office\n\nA document written in a word processor made in Python.")]),
        ("notepadvar", [("type", "Notes for the video:\n- show the SQL tools\n- open a PDF\n- draw something")]),
        ("xlcvarrrr", [("wait", 2)]),
        ("calendarvar", [("wait", 2)]),
    ],
    "sql": [
        ("sqlmanagerVARIABLE", [("sql", "SELECT app_name, username FROM accounts ORDER BY app_name LIMIT 25;")]),
        ("sqlexecwdVAR", [("sql", "SELECT folder, COUNT(*) AS messages FROM emails GROUP BY folder;")]),
        ("sqlcrvar", [("wait", 2)]),
        ("sqldiagramvaR", [("wait", 2)]),
        ("bpkdshgraphvar", [("wait", 3)]),
        ("plotterVAR", [("wait", 2)]),
    ],
    "pdf": [
        ("pdfeditorVARvar", [("open", "pdf"), ("wait", 2)]),
        ("pdfviewervar", [("open", "pdf"), ("wait", 2)]),
        ("readervar", [("open", "pdf"), ("wait", 2)]),
        ("MDvar", [("wait", 2)]),
    ],
    "graphics": [
        ("paintvar", [("draw", "star"), ("draw", "wave")]),
        ("pxvar", [("draw", "house")]),
        ("wbpvar", [("draw", "spiral")]),
        ("mindmapvar", [("wait", 2)]),
        ("imgedvar", [("open", "png"), ("wait", 2)]),
    ],
    "network": [
        ("topologyVAR", [("wait", 3)]),
        ("disktoolutilityvar", [("wait", 3)]),
        ("hardmvar", [("wait", 3)]),
        ("proc_varr", [("wait", 3)]),
    ],
    "code": [
        ("vscodevar", [("type", "def hello(name):\n    return 'Hello, ' + name + ' from Bitpack 95!'\n\nprint(hello('YouTube'))\n")]),
        ("regtestvar", [("type", "[A-Z][a-z]+ \\d+")]),
        ("codeanaliservisvar", [("wait", 3)]),
        ("postmanvar", [("wait", 2)]),
    ],
    "utilities": [
        ("graphcalcvar", [("type", "sin(x) * x")]),
        ("calculatorvarrr", [("wait", 2)]),
        ("programmercalcvar", [("wait", 2)]),
        ("convcalcvar", [("wait", 2)]),
        ("clipboardVAR", [("wait", 2)]),
    ],
}

# ════════════════════════════════════════ look ═════════════════════════════════════════════════════════════════
TEAL, FACE, SHADOW, LIGHT, NAVY, BLACK = "#008080", "#c0c0c0", "#808080", "#ffffff", "#000080", "#000000"
AMBER = "#f7a400"
UI = ("MS Sans Serif", 8)
UI_B = ("MS Sans Serif", 8, "bold")

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "Bitpack.py")
DB = os.path.join(HERE, "Config", "dbo_bitpack.db")
BACKUP = os.path.join(HERE, "Config", "dbo_bitpack_before_demo.db")
LOG = os.path.join(HERE, "bitpack_demo_log.txt")
INSPECT = os.path.join(HERE, "bitpack_demo_inspect.txt")
SAMPLES = {}                                               # kind -> a sample file made for the tour
NAMESPACE = {}
SPEED = 1.0


def arg_value(name, default):
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            try:
                return float(sys.argv[i + 1])
            except ValueError:
                pass
    return default


def arg_text(name):
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return ""


def make_samples():
    """The files the tour opens: a PDF (two pages, written by hand - no library needed), a PNG, a CSV, a text."""
    folder = os.path.join(HERE, "Config", "demo_files")
    os.makedirs(folder, exist_ok=True)
    pages = [("Bitpack 95", "A PDF opened by the tour.", "Page 1 of 2"),
             ("Inside Bitpack", "One folder, one SQLite file, more than a hundred tools.", "Page 2 of 2")]
    objects = ["<< /Type /Catalog /Pages 2 0 R >>", ""]
    kids = []
    for number, (title, line, foot) in enumerate(pages):
        content = ("BT /F1 28 Tf 72 720 Td (%s) Tj ET BT /F1 14 Tf 72 680 Td (%s) Tj ET "
                   "BT /F1 10 Tf 72 60 Td (%s) Tj ET" % (title, line, foot))
        objects.append("<< /Length %d >>\nstream\n%s\nendstream" % (len(content), content))
        objects.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents %d 0 R "
                       "/Resources << /Font << /F1 %d 0 R >> >> >>" % (len(objects), 3 + 2 * len(pages)))
        kids.append("%d 0 R" % len(objects))
    objects[1] = "<< /Type /Pages /Kids [%s] /Count %d >>" % (" ".join(kids), len(pages))
    objects.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    out, offsets = "%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out.encode("latin-1")))
        out += "%d 0 obj\n%s\nendobj\n" % (number, body)
    xref = len(out.encode("latin-1"))
    out += "xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += "".join("%010d 00000 n \n" % o for o in offsets)
    out += "trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    pdf = os.path.join(folder, "Bitpack_demo.pdf")
    with open(pdf, "wb") as fh:
        fh.write(out.encode("latin-1"))
    SAMPLES["pdf"] = pdf
    csv = os.path.join(folder, "Bitpack_demo.csv")
    with open(csv, "w", encoding="utf-8") as fh:
        fh.write("tool,family,lines\nTicket System,office,4000\nSQL Management Studio,sql,9600\n"
                 "PDF Editor,documents,4700\nPaint,graphics,2300\n")
    SAMPLES["csv"] = csv
    txt = os.path.join(folder, "Bitpack_demo.txt")
    with open(txt, "w", encoding="utf-8") as fh:
        fh.write("Bitpack 95\nA text file opened by the tour.\n")
    SAMPLES["txt"] = txt
    SAMPLES["db"] = DB
    try:
        from PIL import Image, ImageDraw
        image = Image.new("RGB", (480, 320), TEAL)
        draw = ImageDraw.Draw(image)
        draw.rectangle((40, 40, 440, 280), fill=FACE, outline=BLACK)
        draw.rectangle((44, 44, 436, 66), fill=NAVY)
        draw.text((52, 48), "Bitpack 95", fill=LIGHT)
        png = os.path.join(folder, "Bitpack_demo.png")
        image.save(png)
        SAMPLES["png"] = png
    except Exception:
        pass


def log(text):
    try:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("%s  %s\n" % (time.strftime("%H:%M:%S"), text))
    except OSError:
        pass


# ════════════════════════════════════════ the pieces on the screen ═════════════════════════════════════════════
def screen(root):
    return root.winfo_screenwidth(), root.winfo_screenheight()


def overlay(root, color):
    """A window over the whole monitor, above everything (also above the taskbar and the title bar of Bitpack
    Desktop). -> (window, canvas, width, height): the size is the real one, measured once it is shown."""
    win = tk.Toplevel(root)
    win.configure(bg=color)
    width, height = screen(root)
    win.geometry("%dx%d+0+0" % (width, height))
    try:
        win.attributes("-alpha", 0.0)
    except tk.TclError:
        pass
    try:
        win.attributes("-fullscreen", True)                   # (the monitor's size, whatever the scaling)
    except tk.TclError:
        win.overrideredirect(True)
    try:
        win.attributes("-topmost", True)
    except tk.TclError:
        pass
    canvas = tk.Canvas(win, bg=color, highlightthickness=0, bd=0)
    canvas.pack(fill="both", expand=True)
    win.update_idletasks()
    win.update()
    width, height = max(canvas.winfo_width(), 200), max(canvas.winfo_height(), 200)

    def keep_on_top():
        try:
            if win.winfo_exists():
                win.lift()
                win.after(300, keep_on_top)
        except tk.TclError:
            pass
    keep_on_top()
    return win, canvas, width, height


def area(root):
    """(x, y, width, height) of the screen as Bitpack Desktop covers it (its window), else the screen."""
    try:
        root.update_idletasks()
        if root.winfo_width() > 600:
            return root.winfo_rootx(), root.winfo_rooty(), root.winfo_width(), root.winfo_height()
    except tk.TclError:
        pass
    width, height = screen(root)
    return 0, 0, width, height


def set_alpha(win, value):
    try:
        win.attributes("-alpha", value)
    except tk.TclError:
        pass


def bevel(canvas, x0, y0, x1, y1, raised=True, fill=FACE):
    """A Windows 95 3D frame."""
    canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline="")
    light, dark = (LIGHT, BLACK) if raised else (BLACK, LIGHT)
    canvas.create_line(x0, y1, x0, y0, x1, y0, fill=light)
    canvas.create_line(x0, y1, x1, y1, x1, y0, fill=dark)
    canvas.create_line(x0 + 1, y1 - 1, x1 - 1, y1 - 1, x1 - 1, y0 + 1, fill=SHADOW if raised else FACE)


class Caption(object):
    """The lower third: a small Windows 95 window above the taskbar - the chapter, its title, a line typed."""
    WIDTH, HEIGHT = 760, 104

    def __init__(self, root):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.withdraw()
        try:
            self.win.attributes("-topmost", True)
        except tk.TclError:
            pass
        self.canvas = tk.Canvas(self.win, width=self.WIDTH, height=self.HEIGHT, bg=FACE, highlightthickness=0, bd=0)
        self.canvas.pack()
        self.y = 0
        self._keep_on_top()

    def _keep_on_top(self):
        try:
            if self.win.winfo_exists():
                if self.win.winfo_viewable():
                    self.win.lift()
                self.win.after(400, self._keep_on_top)
        except tk.TclError:
            pass

    def show(self, number, total, title, text):
        """A generator: slides in, then types the line."""
        c = self.canvas
        c.delete("all")
        w, h = self.WIDTH, self.HEIGHT
        bevel(c, 0, 0, w - 1, h - 1)
        c.create_rectangle(3, 3, w - 4, 22, fill=NAVY, outline="")
        c.create_text(9, 12, anchor="w", text="%s  -  the tour" % TITLE, font=UI_B, fill=LIGHT)
        c.create_text(w - 10, 12, anchor="e", text="%d of %d" % (number, total), font=UI_B, fill=LIGHT)
        for i in range(total):                                 # where we are in the tour
            x = w - 18 - (total - i) * 12 - 60
            c.create_rectangle(x, 8, x + 9, 16, fill=LIGHT if i < number else NAVY, outline=LIGHT)
        c.create_text(18, 44, anchor="w", text=title, font=("MS Sans Serif", 14, "bold"), fill=BLACK)
        line = c.create_text(18, 76, anchor="w", text="", font=("MS Sans Serif", 10), fill=BLACK, width=w - 36)
        ax, ay, aw, ah = area(self.root)
        x = ax + (aw - w) // 2
        bottom = ay + ah
        target = bottom - h - 40                                  # (above the taskbar)
        self.win.deiconify()
        for step in range(9):                                  # slides up from the bottom
            y = bottom - int((bottom - target) * (1 - (1 - (step + 1) / 9.0) ** 3))
            self.win.geometry("%dx%d+%d+%d" % (w, h, x, y))
            yield 0.025
        for i in range(1, len(text) + 1):
            c.itemconfig(line, text=text[:i])
            yield 0.022

    def hide(self):
        try:
            self.win.withdraw()
        except tk.TclError:
            pass


def countdown(root, seconds):
    """A generator: a black screen counting down (time to start the recording)."""
    if seconds <= 0:
        return
    win, c, width, height = overlay(root, BLACK)
    set_alpha(win, 1.0)
    c.create_text(width // 2, height // 2 + 90, text="Start the recording now", font=("Arial", 16), fill=SHADOW)
    number = c.create_text(width // 2, height // 2 - 20, text="", font=("Arial", 96, "bold"), fill=LIGHT)
    for left in range(int(seconds), 0, -1):
        c.itemconfig(number, text=str(left))
        yield 1.0 / SPEED                                      # (real seconds, whatever the speed)
    win.destroy()


def intro(root):
    """A generator: the teal screen with a Windows 95 window that starts Bitpack."""
    win, c, width, height = overlay(root, TEAL)
    w, h = 560, 250
    x0, y0 = window95(c, width, height, w, h, "Starting %s" % TITLE)
    logo(c, x0 + 46, y0 + 62)
    c.create_text(x0 + 108, y0 + 70, anchor="w", text=TITLE, font=("Arial Black", 34), fill=BLACK)
    c.create_text(x0 + 106, y0 + 68, anchor="w", text=TITLE, font=("Arial Black", 34), fill=NAVY)
    line = c.create_text(x0 + 110, y0 + 116, anchor="w", text="", font=("MS Sans Serif", 11), fill=BLACK)
    bevel(c, x0 + 30, y0 + 160, x0 + w - 30, y0 + 186, raised=False, fill=LIGHT)
    c.create_text(x0 + 30, y0 + 214, anchor="w", text=CREDITS, font=UI, fill=SHADOW)
    for step in range(11):
        set_alpha(win, step / 10.0)
        yield 0.03
    for i in range(1, len(TAGLINE) + 1):
        c.itemconfig(line, text=TAGLINE[:i])
        yield 0.03
    blocks = (w - 66) // 14
    for i in range(blocks):                                    # the segmented progress bar
        bx = x0 + 34 + i * 14
        c.create_rectangle(bx, y0 + 164, bx + 10, y0 + 182, fill=NAVY, outline="")
        yield 0.045
    yield 0.6
    for step in range(10, -1, -1):
        set_alpha(win, step / 10.0)
        yield 0.03
    win.destroy()


def window95(c, width, height, w, h, title):
    """Draws a Windows 95 window in the middle of a canvas -> (x0, y0)."""
    x0, y0 = (width - w) // 2, (height - h) // 2
    c.create_rectangle(x0 + 6, y0 + 6, x0 + w + 6, y0 + h + 6, fill="#004848", outline="")
    bevel(c, x0, y0, x0 + w, y0 + h)
    c.create_rectangle(x0 + 3, y0 + 3, x0 + w - 3, y0 + 22, fill=NAVY, outline="")
    c.create_text(x0 + 10, y0 + 12, anchor="w", text=title, font=UI_B, fill=LIGHT)
    return x0, y0


def logo(c, x, y, size=19):
    for i, color in enumerate(("#ff0000", "#00a000", "#0000ff", "#ffd000")):   # a four-colour window mark
        cx, cy = x + (i % 2) * (size + 3), y + (i // 2) * (size + 3)
        c.create_rectangle(cx, cy, cx + size, cy + size, fill=color, outline=BLACK)


def robust(root):
    """A generator: the slide of what Bitpack runs without - one line after the other, with a check mark."""
    win, c, width, height = overlay(root, TEAL)
    w = min(760, width - 60)
    h = 120 + 46 * len(ROBUST_LINES)
    x0, y0 = window95(c, width, height, w, h, "%s - %s" % (TITLE, ROBUST_TITLE))
    c.create_text(x0 + 24, y0 + 50, anchor="w", text=ROBUST_TITLE, font=("Arial Black", 20), fill=NAVY)
    c.create_text(x0 + 24, y0 + 82, anchor="w", text=ROBUST_INTRO, font=("MS Sans Serif", 10), fill=BLACK,
                  width=w - 48)
    for step in range(11):
        set_alpha(win, step / 10.0)
        yield 0.03
    yield 1.2
    for i, (head, example) in enumerate(ROBUST_LINES):
        y = y0 + 118 + i * 46
        box = c.create_rectangle(x0 + 24, y - 9, x0 + 42, y + 9, fill=LIGHT, outline=BLACK)
        yield 0.35
        c.create_line(x0 + 28, y, x0 + 32, y + 5, x0 + 39, y - 6, fill="#008000", width=3)
        c.create_text(x0 + 54, y - 7, anchor="w", text=head, font=("MS Sans Serif", 10, "bold"), fill=BLACK)
        line = c.create_text(x0 + 54, y + 10, anchor="w", text="", font=("MS Sans Serif", 9), fill="#303030",
                             width=w - 80)
        for k in range(1, len(example) + 1, 2):
            c.itemconfig(line, text=example[:k + 1])
            yield 0.018
        yield 0.9
    yield 3.0
    for step in range(10, -1, -1):
        set_alpha(win, step / 10.0)
        yield 0.03
    win.destroy()


def outro(root):
    """A generator: the end - a Windows 95 window on teal, like the intro."""
    win, c, width, height = overlay(root, TEAL)
    w, h = min(560, width - 60), 230
    x0, y0 = window95(c, width, height, w, h, TITLE)
    logo(c, x0 + 40, y0 + 52)
    c.create_text(x0 + 104, y0 + 70, anchor="w", text=TITLE, font=("Arial Black", 30), fill=NAVY)
    for step in range(11):
        set_alpha(win, step / 10.0)
        yield 0.05
    for i, text in enumerate(OUTRO_LINES):
        item = c.create_text(x0 + 40, y0 + 130 + i * 28, anchor="w", text="", width=w - 80,
                             font=("MS Sans Serif", 11, "bold") if i == 0 else ("MS Sans Serif", 10),
                             fill=BLACK if i < 2 else SHADOW)
        for k in range(1, len(text) + 1):
            c.itemconfig(item, text=text[:k])
            yield 0.025
        yield 0.6
    yield 4.0
    return win


# ════════════════════════════════════════ the director ═════════════════════════════════════════════════════════
class Director(object):
    """Runs the tour: every chapter is a generator; a number it yields is a pause in seconds. Whatever would wait
    (opening a tool, a message box) is started with after(), so the tour goes on inside it."""

    def __init__(self):
        self.root = None
        self.caption = None
        self.desk = None
        self.started = False
        self.intro_done = False
        self.ticket_id = None
        self.total = len(CHAPTERS)
        self.number = 0

    # ----- running generators ------------------------------------------------------------------------------------
    def drive(self, gen, then=None):
        try:
            wait = next(gen)
        except StopIteration:
            if then:
                self.root.after(10, then)
            return
        except Exception:
            log("a step stopped:\n" + traceback.format_exc())
            if then:
                self.root.after(10, then)
            return
        try:
            self.root.after(max(1, int(float(wait or 0) * 1000 * SPEED)), lambda: self.drive(gen, then))
        except tk.TclError:
            pass

    def later(self, action, ms=10):
        """Something that waits (a tool, a message box): started on its own, the tour goes on meanwhile."""
        def run():
            try:
                action()
            except BaseException:
                log("an action stopped:\n" + traceback.format_exc())
        self.root.after(ms, run)

    # ----- the mouse and the keyboard -----------------------------------------------------------------------------
    def point(self, widget=None, xy=None, frames=16):
        """A generator: the mouse pointer glides to the middle of a widget (or to a point of the screen)."""
        root = self.root
        try:
            if widget is not None:
                widget.update_idletasks()
                tx, ty = widget.winfo_rootx() + widget.winfo_width() // 2, widget.winfo_rooty() + widget.winfo_height() // 2
            else:
                tx, ty = xy
            sx, sy = root.winfo_pointerxy()
        except tk.TclError:
            return
        for i in range(1, frames + 1):
            t = i / float(frames)
            t = t * t * (3 - 2 * t)                            # ease in and out
            x, y = int(sx + (tx - sx) * t), int(sy + (ty - sy) * t)
            try:
                root.event_generate("<Motion>", warp=True, x=x - root.winfo_rootx(), y=y - root.winfo_rooty())
            except tk.TclError:
                return
            yield 0.022

    def type(self, widget, text, keys=True, pause=0.055):
        """A generator: types the text letter by letter (an Entry or a Text)."""
        for ch in text:
            try:
                if isinstance(widget, tk.Text):
                    widget.insert("end", ch)
                    widget.see("end")
                else:
                    widget.insert("end", ch)
                    widget.icursor("end")
                if keys:
                    widget.event_generate("<KeyRelease>")
            except tk.TclError:
                return
            yield pause * (2.2 if ch in " .,\n" else 1.0)

    def dismiss(self, words, seconds):
        """Closes the message box with these words after a while (the boxes wait for a click)."""
        def close():
            for win in self.windows():
                if win.winfo_class() != "Toplevel":
                    continue
                if any(words in text for text in self.texts(win)):
                    try:
                        win.destroy()
                    except tk.TclError:
                        pass
                    return
        self.root.after(int(seconds * 1000 * SPEED), close)

    def windows(self):
        found, stack = [], [self.root]
        while stack:
            w = stack.pop()
            try:
                for child in w.winfo_children():
                    stack.append(child)
                    if child.winfo_class() in ("Toplevel", "Tk"):
                        found.append(child)
            except tk.TclError:
                pass
        return found

    @staticmethod
    def texts(win):
        found, stack = [], [win]
        while stack:
            w = stack.pop()
            try:
                for child in w.winfo_children():
                    stack.append(child)
                    if child.winfo_class() == "Label":
                        found.append(str(child.cget("text")))
            except tk.TclError:
                pass
        return found

    @staticmethod
    def find(class_name):
        """The last object of this class whose window is still there (Mail Express: not the welcome mail)."""
        found = [o for o in gc.get_objects() if type(o).__name__ == class_name]
        for item in reversed(found):
            window = getattr(item, "rootmailoutlook", None) or getattr(item, "root", None) or \
                getattr(item, "rootW95dist", None)
            try:
                if window is None or window.winfo_exists():
                    return item
            except tk.TclError:
                continue
        return None

    def session_root(self, variable):
        for s in list(getattr(self.desk, "_tool_sessions", [])):
            if s.variable == variable and s.roots:
                return s.roots[0]
        return None

    def open_tool(self, variable):
        entry = self.desk._search_program(variable=variable)
        if entry is None:
            log("not in Start > Programs: %s" % variable)
            return False
        self.later(lambda: self.desk.open_program(entry))
        return True

    def end_tool(self, variable):
        for s in list(getattr(self.desk, "_tool_sessions", [])):
            if s.variable == variable:
                try:
                    self.desk._close_program_end("tool", s)
                except Exception:
                    log("End Task %s:\n%s" % (variable, traceback.format_exc()))

    # ----- what is in a tool's window --------------------------------------------------------------------------------
    @staticmethod
    def descendants(window):
        found, stack = [], [window]
        while stack:
            w = stack.pop()
            try:
                for child in w.winfo_children():
                    stack.append(child)
                    found.append(child)
            except tk.TclError:
                pass
        return found

    def biggest(self, window, classes):
        best, size = None, 0
        for w in self.descendants(window):
            try:
                if w.winfo_class() in classes and w.winfo_ismapped():
                    if str(w.cget("state")) == "disabled":
                        continue
                    area_ = w.winfo_width() * w.winfo_height()
                    if area_ > size:
                        best, size = w, area_
            except tk.TclError:
                pass
        return best

    def button(self, window, pattern):
        import re
        for w in self.descendants(window):
            try:
                if w.winfo_class() in ("Button", "Menubutton", "Label") and re.search(pattern, str(w.cget("text")), re.I):
                    if w.winfo_class() == "Label" and not w.bind("<Button-1>"):
                        continue
                    if w.winfo_ismapped() and str(w.cget("state")) != "disabled":
                        return w
            except tk.TclError:
                pass
        return None

    def menu_command(self, window, pattern):
        """(menu, index) of the first menu command whose label matches."""
        import re
        for w in self.descendants(window):
            try:
                if w.winfo_class() != "Menu":
                    continue
                last = w.index("end")
                for index in range(0, (last if last is not None else -1) + 1):
                    if w.type(index) == "command" and re.search(pattern, str(w.entrycget(index, "label")), re.I):
                        return w, index
            except tk.TclError:
                pass
        return None

    def press(self, widget):
        """A generator: the mouse goes to the widget, it is pressed."""
        yield from self.point(widget, frames=12)
        yield 0.25
        try:
            if widget.winfo_class() in ("Button", "Menubutton"):
                widget.invoke()
            else:
                widget.event_generate("<Button-1>")
                widget.event_generate("<ButtonRelease-1>")
        except tk.TclError:
            pass

    def answer_next_open(self, path):
        """The next Open window of a tool answers this file by itself (once)."""
        self.open_answer = path

    def install_open_answer(self, namespace):
        import tkinter.filedialog as dialogs
        director = self
        holders = [vars(dialogs), namespace]
        for name in ("askopenfilename", "askopenfilenames", "askopenfile"):
            real = getattr(dialogs, name, None)
            if real is None or getattr(real, "_demo", False):
                continue

            def answer(*args, _real=real, _name=name, **options):
                path = getattr(director, "open_answer", None)
                if path:
                    director.open_answer = None
                    log("Open answered with %s" % path)
                    if _name == "askopenfilenames":
                        return (path,)
                    if _name == "askopenfile":
                        return open(path, options.get("mode", "r"))
                    return path
                return _real(*args, **options)
            answer._demo = True
            for holder in holders:
                try:
                    if holder.get(name) == real:
                        holder[name] = answer
                except Exception:
                    pass

    # ----- one tool: opened, used a little, closed ------------------------------------------------------------------
    def use_tool(self, variable, actions):
        if not self.open_tool(variable):
            return
        for _ in range(20):                                   # (up to 5 s for its window)
            yield 0.25
            if self.session_root(variable) is not None:
                break
        window = self.session_root(variable)
        if window is None:
            log("no window for %s" % variable)
            self.end_tool(variable)
            return
        yield 1.2
        try:
            window.lift()
        except tk.TclError:
            pass
        yield from self.point(window, frames=12)
        for action in actions:
            kind, value = action[0], action[1] if len(action) > 1 else None
            try:
                yield from self.act(window, kind, value)
            except Exception:
                log("%s: %s %r stopped:\n%s" % (variable, kind, value, traceback.format_exc()))
        yield TOOL_SECONDS
        self.end_tool(variable)
        yield 0.8

    def act(self, window, kind, value):
        if kind == "wait":
            yield float(value or 1)
        elif kind == "type":
            field = self.biggest(window, ("Text", "Entry"))
            if field is not None:
                yield from self.point(field, frames=10)
                field.focus_force()
                yield from self.type(field, value, keys=False, pause=0.04)
        elif kind == "sql":
            field = self.biggest(window, ("Text",)) or self.biggest(window, ("Entry",))
            if field is None:
                return
            yield from self.point(field, frames=10)
            field.focus_force()
            if isinstance(field, tk.Text):
                field.delete("1.0", "end")
            else:
                field.delete(0, "end")
            yield from self.type(field, value, keys=False, pause=0.045)
            yield 0.6
            run = self.button(window, r"^\W*(run|execute|exec|go)\b|\bf5\b|^\W*▶")
            if run is not None:
                yield from self.press(run)
            else:
                found = self.menu_command(window, r"^(run|execute)")
                if found:
                    found[0].invoke(found[1])
                else:
                    for keys in ("<F5>", "<Control-Return>"):
                        field.event_generate(keys)
            yield 2.5
        elif kind == "click":
            target = self.button(window, value)
            if target is not None:
                yield from self.press(target)
            yield 1.0
        elif kind == "menu":
            found = self.menu_command(window, value)
            if found:
                found[0].invoke(found[1])
            yield 1.0
        elif kind == "open":
            path = SAMPLES.get(value)
            if not path:
                return
            self.answer_next_open(path)
            target = self.button(window, r"^\W*open\b")
            if target is not None:
                yield from self.press(target)
            else:
                found = self.menu_command(window, r"^open")
                if found:
                    self.later(lambda: found[0].invoke(found[1]))
                else:
                    for keys in ("<Control-o>",):
                        window.event_generate(keys)
            yield 2.0
            self.open_answer = None
        elif kind == "draw":
            canvas = self.biggest(window, ("Canvas",))
            if canvas is not None:
                yield from self.draw(canvas, value)
        elif kind == "keys":
            target = window.focus_get() or window
            target.event_generate(value)
            yield 0.5

    def draw(self, canvas, shape):
        """A generator: draws a shape with the mouse (press, moves, release) in the middle of a canvas."""
        import math
        w, h = canvas.winfo_width(), canvas.winfo_height()
        cx, cy, r = w // 2, h // 2, max(30, min(w, h) // 3)
        if shape == "star":
            points = []
            for i in range(11):
                angle = -math.pi / 2 + i * math.pi * 4 / 5
                points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        elif shape == "wave":
            points = [(cx - r + i * 2 * r / 40.0, cy + r // 2 + math.sin(i / 3.0) * r / 4) for i in range(41)]
        elif shape == "house":
            points = [(cx - r // 2, cy + r // 2), (cx - r // 2, cy - r // 6), (cx, cy - r // 2), (cx + r // 2, cy - r // 6),
                      (cx + r // 2, cy + r // 2), (cx - r // 2, cy + r // 2)]
        else:
            points = [(cx + math.cos(t / 6.0) * t * r / 90.0, cy + math.sin(t / 6.0) * t * r / 90.0) for t in range(90)]
        full = []                                             # (many small steps, so it is a line)
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            for k in range(6):
                full.append((x0 + (x1 - x0) * k / 6.0, y0 + (y1 - y0) * k / 6.0))
        full.append(points[-1])
        x, y = full[0]
        yield from self.point(xy=(canvas.winfo_rootx() + int(x), canvas.winfo_rooty() + int(y)), frames=10)
        try:
            canvas.event_generate("<ButtonPress-1>", x=int(x), y=int(y))
            for x, y in full[1:]:
                self.root.event_generate("<Motion>", warp=True, x=canvas.winfo_rootx() + int(x) - self.root.winfo_rootx(),
                                         y=canvas.winfo_rooty() + int(y) - self.root.winfo_rooty())
                canvas.event_generate("<B1-Motion>", x=int(x), y=int(y), state=0x100)
                yield 0.012
            canvas.event_generate("<ButtonRelease-1>", x=int(x), y=int(y))
        except tk.TclError:
            pass
        yield 0.6

    def family(self, key):
        """A generator: the chapter of a family of tools - each one opened, used a little and closed."""
        yield from self.chapter(key)
        for variable, actions in TOUR.get(key, []):
            yield from self.use_tool(variable, actions)

    def inspect(self, variables):
        """A generator: writes what is in the windows of these tools (to tune the tour)."""
        with open(INSPECT, "w", encoding="utf-8") as fh:
            for variable in variables:
                fh.write("===== %s =====\n" % variable)
                if not self.open_tool(variable):
                    fh.write("   not in Start > Programs\n\n")
                    continue
                window = None
                for _ in range(24):
                    yield 0.25
                    window = self.session_root(variable)
                    if window is not None:
                        break
                yield 2.0
                if window is None:
                    fh.write("   no window\n\n")
                    continue
                for w in self.descendants(window):
                    try:
                        text = ""
                        if w.winfo_class() in ("Button", "Label", "Menubutton", "Checkbutton", "Radiobutton"):
                            text = str(w.cget("text"))[:50]
                        line = "   %-12s %5dx%-5d %s %s" % (w.winfo_class(), w.winfo_width(), w.winfo_height(),
                                                            str(w)[-40:], repr(text) if text else "")
                        if w.winfo_class() == "Menu":
                            last = w.index("end")
                            labels = [str(w.entrycget(i, "label")) for i in range(0, (last or -1) + 1)
                                      if w.type(i) in ("command", "cascade")]
                            line += " menu: %s" % ", ".join(labels)
                        fh.write(line + "\n")
                    except tk.TclError:
                        pass
                fh.write("\n")
                self.end_tool(variable)
                yield 1.0
        log("inspect written: %s" % INSPECT)
        self.desk.shutdown_computer()

    def chapter(self, key):
        self.number += 1
        title, text = CHAPTERS[key]
        log("chapter %d: %s" % (self.number, title))
        yield from self.caption.show(self.number, self.total, title, text)
        yield 1.2

    # ----- the start: the login ------------------------------------------------------------------------------------
    def login(self, window, user_entry, password_entry, button):
        """Called by Bitpack at its login window (instead of w95_auto_login): countdown, intro, typed login."""
        self.root = window
        user, password = account(LOGIN_ACCOUNT)

        def steps():
            yield 1.0
            yield from countdown(window, arg_value("--countdown", 5))
            yield from intro(window)
            yield from robust(window)
            self.intro_done = True
            yield from self.point(user_entry)
            user_entry.delete(0, "end")
            password_entry.delete(0, "end")
            user_entry.focus_force()
            yield from self.type(user_entry, user, keys=False, pause=0.09)
            yield 0.3
            yield from self.point(password_entry)
            password_entry.focus_force()
            yield from self.type(password_entry, password, keys=False, pause=0.09)
            yield 0.4
            yield from self.point(button)
            yield 0.3
            button.invoke()
        self.drive(steps())

    def desktop_ready(self, root):
        """Bitpack Desktop is up: the tour starts once its programs are there."""
        if self.started:
            return
        desk = self.find("Windows95Desktop")
        if desk is None or not hasattr(desk, "PROGRAMS"):
            root.after(1000, lambda: self.desktop_ready(root))
            return
        self.started = True
        self.desk, self.root = desk, desk.rootW95dist
        self.caption = Caption(self.root)
        self.install_open_answer(NAMESPACE)
        log("the desktop is up: the tour starts")

        def first():
            if not self.intro_done:                           # (logged in by hand: the intro now)
                yield from countdown(self.root, arg_value("--countdown", 5))
                yield from intro(self.root)
                yield from robust(self.root)
            yield 2.0
        self.drive(first(), then=self.tour)

    # ----- the tour -------------------------------------------------------------------------------------------------
    def tour(self):
        inspect = arg_text("--inspect")
        if inspect:
            self.drive(self.inspect([v.strip() for v in inspect.split(",") if v.strip()]))
            return
        order = [("desktop", self.ch_desktop), ("start", self.ch_start), ("nodeps", self.ch_nodeps)]
        order += [(key, (lambda k=key: self.family(k))) for key in ("office", "sql", "pdf", "graphics", "network",
                                                                    "code", "utilities")]
        order += [("mail", self.ch_mail), ("ticket", self.ch_ticket), ("reply", self.ch_reply),
                  ("rating", self.ch_rating), ("find", self.ch_find), ("help", self.ch_help)]
        only = [k.strip() for k in (arg_text("--only") or "").split(",") if k.strip()]
        if only:
            order = [(k, f) for k, f in order if k in only]
        self.total = len(order)
        chapters = [f for _k, f in order] + [self.ch_end]

        def next_chapter():
            if not chapters:
                return
            gen = chapters.pop(0)()
            self.drive(gen, then=next_chapter)
        next_chapter()

    def ch_desktop(self):
        yield from self.chapter("desktop")
        canvas = getattr(self.desk, "desktop_frame", None)
        for item in list(getattr(self.desk, "desktop_items", []))[:6]:
            try:
                box = canvas.bbox(item["picture"])
                if box:
                    yield from self.point(xy=(canvas.winfo_rootx() + (box[0] + box[2]) // 2,
                                              canvas.winfo_rooty() + (box[1] + box[3]) // 2))
                    yield 0.35
            except (tk.TclError, KeyError, TypeError):
                pass
        yield 1.0

    def ch_start(self):
        yield from self.chapter("start")
        self.desk.show_start_menu()
        yield 1.5
        menu = getattr(self.desk, "start_menu", None)
        if menu is not None:
            yield from self.point(xy=(menu.winfo_rootx() + 90, menu.winfo_rooty() + menu.winfo_height() // 3))
        yield 1.0
        entry = getattr(self.desk, "_search_entry", None)
        if entry is not None:
            yield from self.point(entry)
            entry.focus_force()
            yield from self.type(entry, "ticket", pause=0.12)
            yield 3.0
            entry.delete(0, "end")
            entry.event_generate("<KeyRelease>")
        yield 0.5
        self.desk.hide_start_menu()
        yield 0.8

    def ch_nodeps(self):
        yield from self.chapter("nodeps")
        try:
            self.desk.create_terminal()
        except Exception:
            log("Command Prompt:\n" + traceback.format_exc())
            return
        yield 1.5
        window = next((w for t, w, _b in reversed(getattr(self.desk, "open_windows", [])) if t == "Command Prompt"),
                      None)
        text = self.biggest(window, ("Text",)) if window is not None else None
        if text is None:
            log("no Command Prompt text")
            return
        yield from self.point(text)
        text.focus_force()
        for command in NODEPS_COMMANDS:
            text.mark_set("insert", "end-1c")
            yield from self.type(text, command, keys=False, pause=0.11)
            yield 0.4
            text.event_generate("<Return>")
            yield 3.5
        yield 1.5
        try:
            self.desk.close_window("Command Prompt", window)
        except Exception:
            try:
                window.destroy()
            except tk.TclError:
                pass
        yield 0.8

    def ch_mail(self):
        yield from self.chapter("mail")
        self.open_tool("emailvariable")
        yield 3.0
        app = self.find("RetroEmailClient")
        app.rootmailoutlook.lift()
        yield 0.8
        app.new_message()
        yield 1.2
        compose = [w for w in self.windows() if w.winfo_class() == "Toplevel" and w.title() == "New Message"][-1]
        yield from self.point(compose.to_entry)
        compose.to_entry.focus_force()
        yield from self.type(compose.to_entry, MAIL["to"], pause=0.14)
        yield 1.4
        compose.to_entry.event_generate("<Return>")             # the suggestion: Bitpack Support
        yield 0.8
        yield from self.point(compose.subject_entry)
        compose.subject_entry.focus_force()
        yield from self.type(compose.subject_entry, MAIL["subject"], keys=False)
        yield from self.point(compose.body_text)
        compose.body_text.focus_force()
        yield from self.type(compose.body_text, MAIL["body"], keys=False, pause=0.04)
        yield 0.8
        self.dismiss("Message sent", 3.2)
        self.later(lambda: app.send_message(compose))
        yield 4.5
        app._w95_reload()
        yield 0.8
        for i, email in enumerate(app.emails):
            if "Received:" in email.get("subject", "") and MAIL["subject"][:20] in email.get("subject", ""):
                yield from self.point(app.email_listbox)
                app.email_listbox.selection_clear(0, "end")
                app.email_listbox.selection_set(i)
                app.on_email_select()
                import re
                found = re.search(r"T-(\d+)", email["subject"])
                self.ticket_id = int(found.group(1)) if found else None
                break
        yield 4.0

    def ch_ticket(self):
        yield from self.chapter("ticket")
        self.open_tool("tichetvar")
        yield 4.0
        td = self.find("TDApp")
        td.root.lift()
        td.view = "open"
        td.fill_views()
        td.fill_list()
        ticket_id = self.ticket_id or max(t["id"] for t in td.store.tickets())
        self.ticket_id = ticket_id
        yield from self.point(td.table)
        td.table.select(ticket_id)
        yield 2.0
        for tab, seconds in (("stream", 3.0), ("flow", 3.5), ("timeline", 3.0), ("overview", 3.0), ("stream", 0.8)):
            button = getattr(td, "tab_buttons", {}).get(tab)
            if button is not None:
                yield from self.point(button, frames=10)
            if tab == "overview":
                td.set_tab("overview")
            else:
                td.table.select(ticket_id)
                td.set_tab(tab)
            yield seconds

    def ch_reply(self):
        yield from self.chapter("reply")
        td = self.find("TDApp")
        td.root.lift()
        td.table.select(self.ticket_id)
        td.set_tab("stream")
        td.msg_kind.set("to requester")
        td.update_composer()
        yield 0.6
        yield from self.point(td.compose)
        td.compose.focus_force()
        yield from self.type(td.compose, REPLY, keys=False, pause=0.04)
        yield 0.6
        yield from self.point(td.post_button)
        td.post_message()
        yield 2.5
        tags = td.store.tags("close", include_inactive=False)
        if tags:
            td.desk.resolve(self.ticket_id, tags[0]["id"], "The print server was restarted; the printer works.")
            td.reload()
            yield 2.5
            td.desk.close(self.ticket_id)
            td.reload()
            td.table.select(self.ticket_id)
            td.mail_kick()
        yield 3.0

    def ch_rating(self):
        yield from self.chapter("rating")
        app = self.find("RetroEmailClient")
        app.rootmailoutlook.lift()
        app.switch_folder("Inbox")
        yield 1.0
        app._w95_reload()
        for i, email in enumerate(app.emails):
            if ("T-%05d] Rate the help" % (self.ticket_id or 0)) in email.get("subject", ""):
                yield from self.point(app.email_listbox)
                app.email_listbox.selection_clear(0, "end")
                app.email_listbox.selection_set(i)
                app.on_email_select()
                break
        yield 2.5
        card = getattr(app, "_w95_card", None)
        if card is None:
            return
        entries, buttons, stack = [], [], [card]
        while stack:
            w = stack.pop()
            for child in w.winfo_children():
                stack.append(child)
                if child.winfo_class() == "Entry":
                    entries.append(child)
                elif child.winfo_class() == "Button" and child.cget("text") == str(RATING[0]):
                    buttons.append(child)
        if entries:
            yield from self.point(entries[0])
            entries[0].focus_force()
            yield from self.type(entries[0], RATING[1], keys=False)
        if buttons:
            yield from self.point(buttons[0])
            yield 0.4
            buttons[0].invoke()
        yield 3.5

    def ch_find(self):
        yield from self.chapter("find")
        app = self.find("RetroEmailClient")
        entry = getattr(app, "_w95_find_entry", None)
        if entry is None:
            return
        yield from self.point(entry)
        entry.focus_force()
        yield from self.type(entry, FIND, keys=False, pause=0.12)
        app._w95_find_now()
        yield 1.0
        if app.emails:
            app.email_listbox.selection_clear(0, "end")
            app.email_listbox.selection_set(0)
            app.on_email_select()
        yield 3.0
        app._w95_find_clear()
        yield 0.8

    def ch_help(self):
        self.end_tool("emailvariable")                          # (the desktop clear for the last chapter)
        self.end_tool("tichetvar")
        yield from self.chapter("help")
        self.desk.help_open()
        yield 3.5
        box = getattr(self.desk, "w95_windows", {}).get("help")
        if box is not None:
            box.close()
        yield 0.6
        self.desk.close_program_open()
        yield 3.5
        box = getattr(self.desk, "w95_windows", {}).get("close-program")
        if box is not None:
            box.close()
        yield 0.8

    def ch_end(self):
        self.caption.hide()
        yield 0.5
        yield from outro(self.root)
        log("the tour ended")
        if "--stay" not in sys.argv:
            self.desk.shutdown_computer()


# ════════════════════════════════════════ starting Bitpack with the director ════════════════════════════════════
def account(variable):
    try:
        conn = sqlite3.connect(DB)
        try:
            row = conn.execute("SELECT username, password FROM accounts WHERE var_value = ? LIMIT 1",
                               (str(variable),)).fetchone()
        finally:
            conn.close()
        if row:
            return row[0], row[1] or ""
    except sqlite3.Error:
        pass
    return "w95dist", ""


class TourGlobals(dict):
    """The globals of Bitpack.py: when it defines w95_auto_login, the director takes its place for this run."""

    def __setitem__(self, key, value):
        if key == "w95_auto_login" and callable(value):
            def w95_auto_login(window, user_entry, password_entry, button, *rest, **named):
                if not DIRECTOR.root:
                    DIRECTOR.login(window, user_entry, password_entry, button)
            value = w95_auto_login
        dict.__setitem__(self, key, value)


DIRECTOR = Director()


def watch_roots():
    """Every Tk window: if it is Bitpack Desktop, the tour starts there."""
    real_init = tk.Tk.__init__

    def init(self, *args, **kwargs):
        real_init(self, *args, **kwargs)

        def look(tries=0):
            try:
                if str(self.title()).startswith("Bitpack Desktop"):
                    self.after(3000, lambda: DIRECTOR.desktop_ready(self))
                elif tries < 20:
                    self.after(500, lambda: look(tries + 1))
            except tk.TclError:
                pass
        self.after(500, look)
    tk.Tk.__init__ = init


def prepare_database():
    shutil.copy2(DB, BACKUP)
    conn = sqlite3.connect(DB)
    try:
        with conn:
            conn.execute("CREATE TABLE IF NOT EXISTS app_flags (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            conn.execute("INSERT OR REPLACE INTO app_flags (key, value) VALUES ('w95dist_restore_session', '0')")
    finally:
        conn.close()


def restore_database():
    if not os.path.isfile(BACKUP):
        print("There is no copy to put back (%s)." % BACKUP)
        return False
    gc.collect()
    try:
        shutil.copy2(BACKUP, DB)
        os.remove(BACKUP)
        print("The database is back as it was before the tour.")
        return True
    except OSError as exc:
        print("The database could not be put back now (%s): run  python bitpack_demo.py --restore" % exc)
        return False


def preview():
    """Only the pieces: countdown, intro, one caption, outro (on a teal window)."""
    root = tk.Tk()
    root.title("Bitpack demo preview")
    width, height = screen(root)
    root.geometry("%dx%d+0+0" % (width, height))
    root.configure(bg=TEAL)
    DIRECTOR.root = root
    DIRECTOR.caption = Caption(root)

    def steps():
        yield from countdown(root, arg_value("--countdown", 3))
        yield from intro(root)
        yield from robust(root)
        DIRECTOR.number = 3
        yield from DIRECTOR.caption.show(4, len(CHAPTERS), *CHAPTERS["mail"])
        yield 2.5
        DIRECTOR.caption.hide()
        win = yield from outro(root)
        root.destroy()
    DIRECTOR.drive(steps())
    root.mainloop()


def main():
    global SPEED
    SPEED = arg_value("--speed", 1.0)
    if "--restore" in sys.argv:
        restore_database()
        return 0
    if "--preview" in sys.argv:
        preview()
        return 0
    if not os.path.isfile(PATH):
        print("Bitpack.py is not next to this script: put bitpack_demo.py in the Bitpack folder.")
        return 1
    os.chdir(HERE)
    if os.path.isfile(LOG):
        os.remove(LOG)
    if "--keep" not in sys.argv:
        prepare_database()
    log("the tour starts (speed %.2f)" % SPEED)
    watch_roots()
    make_samples()
    source = open(PATH, encoding="utf-8").read()
    namespace = TourGlobals(__name__="__main__", __file__=PATH, __builtins__=__builtins__)
    global NAMESPACE
    NAMESPACE = namespace
    sys.argv = [PATH]
    try:
        exec(compile(source, PATH, "exec"), namespace)
    except SystemExit:
        pass
    finally:
        if "--keep" not in sys.argv and os.path.isfile(BACKUP):
            restore_database()
    return 0


if __name__ == "__main__":
    _keep = "--keep" in sys.argv
    _code = main()
    sys.exit(_code)