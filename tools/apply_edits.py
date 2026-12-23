# Правки в исходниках Telegram Desktop. Запускать один раз на чистом дереве.
import re,sys
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
crlf=set()
R=sys.argv[1]+'/Telegram/'; out={}
def ed(f,*pairs):
    s=out.get(f) or open(R+f,encoding='utf-8',newline='').read()
    if '\r\n' in s: crlf.add(f); s=s.replace('\r\n','\n')
    for old,new,n in pairs:
        c=s.count(old)
        if c!=n: sys.exit(f'{f}: ждал {n}, нашёл {c}: {old[:70]!r}')
        s=s.replace(old,new)
    out[f]=s
S='SourceFiles/'
ed('lib_ui/CMakeLists.txt',('    ui/effects/fade_animation.h\n','    ui/effects/fade_animation.h\n    ui/effects/plavno.cpp\n    ui/effects/plavno.h\n',1))
ed('lib_ui/ui/effects/animations.h',
 ('#include "ui/effects/animation_value.h"\n','#include "ui/effects/animation_value.h"\n#include "ui/effects/plavno.h"\n',1),
 ('duration * anim::SlowMultiplier();','Plavno::ScaleDuration(\n\t\tduration * anim::SlowMultiplier());',1))
ed('CMakeLists.txt',('    settings/settings_experimental.cpp\n','    plavno/plavno_key.cpp\n    plavno/plavno_key.h\n    plavno/plavno_settings.cpp\n    plavno/plavno_settings.h\n    settings/settings_experimental.cpp\n',1))
# переход
ed(S+'window/window_slide_animation.cpp',
 ('#include "styles/style_basic.h"\n','#include "ui/effects/plavno.h"\n#include "styles/style_basic.h"\n#include "styles/palette.h"\n',1),
 ('void SlideAnimation::paintContents(QPainter &p) const {\n\tconst auto retina = style::DevicePixelRatio();\n\n\tconst auto slideLeft = (_direction == SlideDirection::FromLeft);\n\tconst auto progress = _animation.value(slideLeft ? 0. : 1.);\n',
  '''// Переходы внутри окна поверх чата и подъём снизу оставлены штатными: там
// содержимое обрезано по скруглённой маске.
bool SlideAnimation::plavno() const {
	return !_withFade
		&& (_direction != SlideDirection::FromBottom)
		&& (::Plavno::CurrentStyle() != ::Plavno::Style::Telegram);
}

void SlideAnimation::paintContents(QPainter &p) const {
	const auto retina = style::DevicePixelRatio();

	const auto slideLeft = (_direction == SlideDirection::FromLeft);
	const auto progress = _animation.value(slideLeft ? 0. : 1.);
	if (_plavno) {
		::Plavno::PaintTransition(
			p,
			_cacheUnder,
			_cacheOver,
			progress,
			::Plavno::CurrentStyle(),
			retina,
			st::windowBg->c);
		return;
	}
''',1),
 ('	return slideLeft ? (1. - progress) : progress;','	return std::clamp(slideLeft ? (1. - progress) : progress, 0., 1.);',1),
 ('	const auto curve = fromBottom ? anim::easeOutQuint : transition();\n	const auto duration = fromBottom\n',
  '''	_plavno = plavno();
	const auto bounce = ::Plavno::BounceOption().value() / 100.;
	const auto curve = _plavno
		? anim::transition([=](float64 delta, float64 dt) {
			return delta * ::Plavno::Spring(dt, bounce);
		})
		: fromBottom
		? anim::easeOutQuint
		: transition();
	const auto duration = _plavno
		? crl::time(::Plavno::DurationOption().value())
		: fromBottom
''',1))
ed(S+'window/window_slide_animation.h',('	void animationCallback();\n','	[[nodiscard]] bool plavno() const;\n	void animationCallback();\n',1),('	bool _withFade = false;\n','	bool _withFade = false;\n	bool _plavno = false;\n',1))
# аватарки
ed(S+'ui/userpic_view.h',('	uint32 shape : 2 = 0;\n','	uint32 shape : 2 = 0;\n	int plavnoRounding = -1;\n',1))
ed(S+'ui/userpic_view.cpp',
 ('#include "ui/painter.h"\n','#include "ui/painter.h"\n#include "ui/effects/plavno.h"\n',1),
 ('	const auto regenerate = (view.cached.size() != QSize(size, size))\n','	const auto rounding = ::Plavno::AvatarOption().value();\n	const auto regenerate = (view.cached.size() != QSize(size, size))\n		|| (view.plavnoRounding != rounding)\n',1),
 ('	view.shape = shapeValue;\n','	view.shape = shapeValue;\n	view.plavnoRounding = rounding;\n',1),
 ('		} else {\n			view.cached = Images::Circle(std::move(view.cached));\n','''		} else if (!::Plavno::AvatarIsCircle()) {
			view.cached = Images::Round(
				std::move(view.cached),
				Images::CornersMask(size
					* ::Plavno::AvatarRadius()
					/ style::DevicePixelRatio()));
		} else {
			view.cached = Images::Circle(std::move(view.cached));
''',1),
 ('		} else {\n			empty->paintCircle(p, 0, 0, size, size);\n','''		} else if (!::Plavno::AvatarIsCircle()) {
			empty->paintRounded(
				p,
				0,
				0,
				size,
				size,
				size * ::Plavno::AvatarRadius());
		} else {
			empty->paintCircle(p, 0, 0, size, size);
''',1))
ed(S+'data/data_peer.cpp',
 ('#include "window/main_window.h" // Window::LogoNoMargin.\n','#include "window/main_window.h" // Window::LogoNoMargin.\n#include "ui/effects/plavno.h"\n',1),
 ('		} else {\n			return Images::Circle(std::move(image));\n','		} else if (!::Plavno::AvatarIsCircle()) {\n			return round(size * ::Plavno::AvatarRadius());\n		} else {\n			return Images::Circle(std::move(image));\n',1),
 ('	} else {\n		peer->ensureEmptyUserpic()->paintCircle(p, 0, 0, size, size);\n','''	} else if (!::Plavno::AvatarIsCircle()) {
		peer->ensureEmptyUserpic()->paintRounded(
			p,
			0,
			0,
			size,
			size,
			size * ::Plavno::AvatarRadius());
	} else {
		peer->ensureEmptyUserpic()->paintCircle(p, 0, 0, size, size);
''',1))
# секунды
ed(S+'history/view/history_view_bottom_info.cpp',
 (': QLocale().toString(_data.date.time(), QLocale::ShortFormat));',': PlavnoTime(_data.date.time()));',1),
 ('[[nodiscard]] QString FormatEditedDate(','''[[nodiscard]] QString PlavnoTime(QTime time) {
	const auto locale = QLocale();
	auto format = locale.timeFormat(QLocale::ShortFormat);
	if (::Plavno::SecondsOption().value() && !format.contains('s')) {
		format.replace(u"mm"_q, u"mm:ss"_q);
	}
	return locale.toString(time, format);
}

[[nodiscard]] QString FormatEditedDate(''',1))
s=out[S+'history/view/history_view_bottom_info.cpp']; i=s.index('#include "ui/'); out[S+'history/view/history_view_bottom_info.cpp']=s[:i]+'#include "ui/effects/plavno.h"\n'+s[i:]
# ключ
K='#include "plavno/plavno_key.h"\n'
for f,n in (('data/components/passkeys.cpp',1),('intro/intro_phone.cpp',1),('intro/intro_qr.cpp',1)):
    ed(S+f,('MTP_int(ApiId)','MTP_int(::Plavno::ApiKeyId())',n),('MTP_string(ApiHash)','MTP_bytes(::Plavno::ApiKeyHash())',n))
    s=out[S+f]; i=s.index('\n',s.index('#include "'))+1; out[S+f]=s[:i]+'\n'+K+s[i:]
f=S+'mtproto/session_private.cpp'; ed(f,('MTP_int(ApiId)','MTP_int(::Plavno::ApiKeyId())',1)); s=out[f]; i=s.index('\n',s.index('#include "'))+1; out[f]=s[:i]+'\n'+K+s[i:]
ed(S+'intro/intro_start.cpp',
 ('#include "intro/intro_qr.h"\n','#include "intro/intro_qr.h"\n#include "intro/intro_widget.h"\n'+K+'#include "ui/layers/generic_box.h"\n#include "window/window_controller.h"\n',1),
 ('u"Telegram Desktop"_q','u"Plavno Desktop"_q',1),
 ('void StartWidget::submit() {\n','void StartWidget::submit() {\n	if (!::Plavno::HasApiKey()) {\n		getData()->controller->show(Box(::Plavno::ApiKeyBox));\n		return;\n	}\n',1))
# пункт в настройках
ed(S+'settings/sections/settings_main.cpp',
 ('#include "settings/sections/settings_advanced.h"\n','#include "plavno/plavno_settings.h"\n#include "settings/sections/settings_advanced.h"\n',1),
 ('	builder.addSectionButton({\n		.title = tr::lng_settings_section_notify(),','	builder.addSectionButton({\n		.title = rpl::single(u"Plavno"_q),\n		.targetSection = PlavnoSection::Id(),\n		.icon = { &st::menuIconPalette },\n		.keywords = { u"animations"_q, u"transitions"_q, u"avatars"_q },\n	});\n\n	builder.addSectionButton({\n		.title = tr::lng_settings_section_notify(),',1))
# имя и отдельность от обычного Telegram
ed(S+'core/version.h',('{53F49750-6209-4FBF-9CA8-7A333C87D1ED}','{B0A6C1E4-7D52-4C0B-9E55-1F3A8D27C6B9}',1),('"Telegram Win (Unofficial)"','"Plavno Desktop Old"',1),('"Telegram Desktop"_cs','"Plavno Desktop"_cs',1),('AppFile = "Telegram"','AppFile = "Plavno"',1))
ed(S+'config.h',('{87A94AB0-E370-4cde-98D3-ACC110C5967D}','{2C8F0D7B-5E19-4B7A-A3C6-90D4E1B7F258}',1))
ed(S+'logs.cpp',('#if (!defined Q_OS_WIN && !defined _DEBUG)','// Plavno: данные всегда в своей папке, даже если .exe лежит рядом\n// с обычным Telegram.\n#if 1 || (!defined Q_OS_WIN && !defined _DEBUG)',1),('OS_MAC_STORE\n		cForceWorkingDir(psAppDataPath());\n','OS_MAC_STORE\n		cForceWorkingDir(psAppDataPath());\n		QDir().mkpath(cWorkingDir());\n',1))
ed(S+'core/application.cpp',('	.description = "Don\'t re-register tg:// URL scheme on autoupdate.",\n','	.description = "Don\'t re-register tg:// URL scheme on autoupdate.",\n	.defaultValue = true, // Plavno: ссылки tg:// остаются за обычным Telegram.\n',1))
W=S+'platform/win/'
ed(W+'windows_app_user_model_id.cpp',('L"Telegram.TelegramDesktop"','L"Plavno.PlavnoDesktop"',1),('u"Telegram.lnk"_q','u"Plavno.lnk"_q',2),('u"Telegram Desktop/Telegram.lnk"_q','u"Plavno Desktop/Plavno.lnk"_q',1),('u"Telegram Win (Unofficial)/Telegram.lnk"_q','u"Plavno Desktop Old/Plavno.lnk"_q',1))
ed(W+'windows_toast_activator.h',('F11932D3-6110-4BBC-9B02-B2EC07A1BD19','6E0B5B1D-93C4-4F6E-8A77-D21F5C0E94A3',2))
ed(W+'specific_win.cpp',('"\\\\Telegram.lnk"','"\\\\Plavno.lnk"',2))
ed('Resources/winrc/Telegram.rc',('"Telegram FZ-LLC"','"Plavno (unofficial Telegram mod)"',1),('"Telegram Desktop"','"Plavno Desktop"',2))
for f,s in out.items(): open(R+f,'w',encoding='utf-8',newline='').write(s.replace('\n','\r\n') if f in crlf else s)
print('готово',len(out))
