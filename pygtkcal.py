import gi
import datetime
import calendar
import urllib.request
import csv
import io

gi.require_version('Gtk', '4.0')
from gi.repository import Gtk, Gdk, Gio, GLib

class CalendarApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id='com.walbrix.calendar')
        self.connect('activate', self.on_activate)
        self.last_displayed_day = None
        self.holidays = {} # {(year, month, day): name}
        self.load_holidays()

    def load_holidays(self):
        url = "https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as response:
                content = response.read().decode('cp932')
                reader = csv.reader(io.StringIO(content))
                next(reader)
                for row in reader:
                    if len(row) >= 2:
                        date_str, name = row[0], row[1]
                        try:
                            dt = datetime.datetime.strptime(date_str, '%Y/%m/%d')
                            self.holidays[(dt.year, dt.month, dt.day)] = name
                        except ValueError:
                            continue
        except Exception as e:
            print(f"祝日データの取得に失敗しました: {e}")

    def on_activate(self, app):
        self.win = Gtk.ApplicationWindow(application=app)
        self.win.set_title("Python GTK4 Calendar")
        self.win.set_default_size(600, 800)
        self.win.set_decorated(False)

        # CSSの読み込み
        css_provider = Gtk.CssProvider()
        css_provider.load_from_data("""
            .main-window {
                background-color: white;
                border: 1px solid #ccc;
            }
            .main-window label {
                padding: 10px;
            }
            .sun {
                color: red;
                font-weight: bold;
            }
            .sat {
                color: blue;
                font-weight: bold;
            }
            .day-name {
                font-weight: bold;
                border-bottom: 3px solid #ccc;
                font-size: 28px;
            }
            .year-label {
                font-size: 20px;
                color: #666;
                margin-bottom: 8px;
            }
            .month-label {
                font-size: 48px;
                font-weight: bold;
            }
            .calendar-grid {
                margin: 15px;
            }
            .day-cell {
                border-top: 1px solid #eee;
            }
            .other-month {
                opacity: 0.5;
            }
            .today-cell {
                background-color: rgba(0, 0, 0, 0.1);
                border: 2px solid #999;
                border-radius: 10px;
            }
            .resize-handle {
                color: #999;
                padding: 5px;
                cursor: nwse-resize;
            }
        """, -1)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        handle = Gtk.WindowHandle()
        self.win.set_child(handle)

        self.main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.main_box.add_css_class("main-window")
        handle.set_child(self.main_box)
        
        self.content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.content_box.set_margin_top(30)
        self.content_box.set_margin_bottom(10)
        self.content_box.set_margin_start(30)
        self.content_box.set_margin_end(30)
        self.content_box.set_vexpand(True)
        self.main_box.append(self.content_box)
        
        self.setup_resize_handle()

        gesture = Gtk.GestureClick()
        gesture.set_button(3)
        gesture.connect("pressed", self.on_right_click_pressed)
        self.main_box.add_controller(gesture)

        self.setup_menu()
        self.update_calendar()
        GLib.timeout_add_seconds(60, self.check_date_change)
        self.win.present()

    def setup_resize_handle(self):
        resize_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        resize_box.set_halign(Gtk.Align.END)
        resize_box.set_valign(Gtk.Align.END)
        self.main_box.append(resize_box)

        self.resize_handle = Gtk.Image.new_from_icon_name("window-resize-symbolic")
        self.resize_handle.add_css_class("resize-handle")
        resize_box.append(self.resize_handle)

        resizer = Gtk.GestureClick()
        resizer.connect("pressed", self.on_resize_pressed)
        self.resize_handle.add_controller(resizer)

    def on_resize_pressed(self, gesture, n_press, x, y):
        surface = self.win.get_native().get_surface()
        if surface:
            event = gesture.get_last_event(None)
            timestamp = event.get_time() if event else Gdk.CURRENT_TIME
            surface.begin_resize(Gdk.SurfaceEdge.SOUTH_EAST, gesture.get_device(), 1, -1, -1, timestamp)

    def setup_menu(self):
        action = Gio.SimpleAction.new("quit", None)
        action.connect("activate", lambda a, p: self.quit())
        self.win.add_action(action)
        menu = Gio.Menu()
        menu.append("終了", "win.quit")
        self.popover = Gtk.PopoverMenu.new_from_model(menu)
        self.popover.set_parent(self.main_box)
        self.popover.set_has_arrow(False)

    def on_right_click_pressed(self, gesture, n_press, x, y):
        rect = Gdk.Rectangle()
        rect.x = x
        rect.y = y
        rect.width = 1
        rect.height = 1
        self.popover.set_pointing_to(rect)
        self.popover.popup()

    def check_date_change(self):
        today = datetime.datetime.now().day
        if today != self.last_displayed_day:
            self.update_calendar()
        return True

    def update_calendar(self):
        while child := self.content_box.get_first_child():
            self.content_box.remove(child)

        now = datetime.datetime.now()
        self.last_displayed_day = now.day

        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=15)
        header_box.set_halign(Gtk.Align.CENTER)
        header_box.set_valign(Gtk.Align.END)
        self.content_box.append(header_box)

        year_label = Gtk.Label(label=f"{now.year}年")
        year_label.add_css_class("year-label")
        year_label.set_valign(Gtk.Align.END)
        header_box.append(year_label)

        month_label = Gtk.Label(label=f"{now.month}月")
        month_label.add_css_class("month-label")
        header_box.append(month_label)

        grid = Gtk.Grid()
        grid.set_column_homogeneous(True)
        grid.set_row_homogeneous(True)
        grid.set_vexpand(True)
        grid.set_hexpand(True)
        grid.add_css_class("calendar-grid")
        self.content_box.append(grid)

        days = ["日", "月", "火", "水", "木", "金", "土"]
        for i, day in enumerate(days):
            label = Gtk.Label(label=day)
            label.add_css_class("day-name")
            if i == 0:
                label.add_css_class("sun")
            elif i == 6:
                label.add_css_class("sat")
            grid.attach(label, i, 0, 1, 1)

        cal = calendar.Calendar(firstweekday=calendar.SUNDAY)
        weeks = cal.monthdatescalendar(now.year, now.month)

        for row_idx, week in enumerate(weeks):
            for col_idx, date in enumerate(week):
                label = Gtk.Label()
                label.set_vexpand(True)
                label.set_valign(Gtk.Align.START)
                label.set_halign(Gtk.Align.START)
                label.add_css_class("day-cell")
                
                if date.month != now.month:
                    label.add_css_class("other-month")
                    # Pango Markup でサイズを強制 (16pt = 16 * 1024)
                    label.set_markup(f"<span size='16384'>{date.day}</span>")
                else:
                    # Pango Markup でサイズを強制 (32pt = 32 * 1024)
                    label.set_markup(f"<span size='32768'>{date.day}</span>")
                
                if date.year == now.year and date.month == now.month and date.day == now.day:
                    label.add_css_class("today-cell")
                
                is_holiday = (date.year, date.month, date.day) in self.holidays
                if col_idx == 0 or is_holiday:
                    label.add_css_class("sun")
                elif col_idx == 6:
                    label.add_css_class("sat")
                
                grid.attach(label, col_idx, row_idx + 1, 1, 1)

if __name__ == '__main__':
    app = CalendarApp()
    app.run(None)
