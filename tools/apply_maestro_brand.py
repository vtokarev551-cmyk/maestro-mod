#!/usr/bin/env python3
"""Apply reproducible MAESTRO MOD UI integration to an official Telegram Android checkout."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
base = root / "TMessagesProj/src/main"
strings = base / "res/values/strings.xml"
settings = base / "java/org/telegram/ui/SettingsActivity.java"
activity = base / "java/org/telegram/ui/MaestroModSettingsActivity.java"

for path in (strings, settings):
    if not path.is_file():
        raise SystemExit(f"Required Telegram source file not found: {path}")

# App label
text = strings.read_text(encoding="utf-8")
updated, count = re.subn(
    r'(<string\s+name="AppName"\s*>).*?(</string>)',
    r'\1MAESTRO MOD\2',
    text,
    count=1,
    flags=re.DOTALL,
)
if count != 1:
    raise SystemExit("Expected exactly one AppName resource; refusing an unsafe patch.")

new_strings = {
    "MaestroModTitle": "MAESTRO MOD",
    "MaestroModSubtitle": "Personal style and Telegram features",
    "MaestroModStars": "Telegram Stars",
    "MaestroModStarsInfo": "Open the official Stars page. Balance and purchases are handled by Telegram.",
    "MaestroModGifts": "Telegram Gifts",
    "MaestroModGiftsInfo": "Open Telegram's real gift picker and send gifts through your account.",
    "MaestroModProfile": "Profile settings",
    "MaestroModProfileInfo": "Edit your real Telegram profile and supported profile appearance.",
    "MaestroModTheme": "Chat appearance",
    "MaestroModThemeInfo": "Choose Telegram themes and chat colors.",
    "MaestroModNotice": "Real Stars, gifts and account data use Telegram servers. Extra decorations that are not supported by Telegram can only be local to this app.",
}
for name, value in new_strings.items():
    pattern = rf'<string\s+name="{name}"\s*>'
    if re.search(pattern, updated):
        continue
    updated = updated.replace("</resources>", f'    <string name="{name}">{value}</string>\n</resources>')
strings.write_text(updated, encoding="utf-8")

# A dedicated MAESTRO MOD entry in the main Settings list.
source = settings.read_text(encoding="utf-8")
entry_anchor = 'items.add(SettingCell.Factory.of(10, IconBackgroundColors.PURPLE.top, IconBackgroundColors.PURPLE.bottom, R.drawable.settings_language, getString(R.string.SettingsLanguage), LocaleController.getCurrentLanguageName()));'
entry = entry_anchor + '\n        items.add(SettingCell.Factory.of(30, 0xFF8B5CF6, 0xFF5B21B6, R.drawable.settings_premium, getString(R.string.MaestroModTitle), getString(R.string.MaestroModSubtitle)));'
if 'getString(R.string.MaestroModTitle)' not in source:
    if entry_anchor not in source:
        raise SystemExit("Could not locate the Settings language row; refusing an unsafe insertion.")
    source = source.replace(entry_anchor, entry, 1)

click_anchor = '            case 10:\n                presentSettingFragment(new LanguageSelectActivity());\n                break;'
click_insert = click_anchor + '\n\n            case 30:\n                presentSettingFragment(new MaestroModSettingsActivity());\n                break;'
if 'new MaestroModSettingsActivity()' not in source:
    if click_anchor not in source:
        raise SystemExit("Could not locate the Settings click handler; refusing an unsafe insertion.")
    source = source.replace(click_anchor, click_insert, 1)
settings.write_text(source, encoding="utf-8")

# Local-only visual decorations. These are stored on this device and never sent to Telegram.
profile = base / "java/org/telegram/ui/ProfileActivity.java"
if not profile.is_file():
    raise SystemExit(f"Required Telegram profile source file not found: {profile}")
profile_source = profile.read_text(encoding="utf-8")
profile_anchor = "        avatarContainer.addView(avatarImage, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));"
profile_patch = profile_anchor + r'''
        // MAESTRO MOD: local-only profile decoration, visible only in this app on this device.
        if (userId == UserConfig.getInstance(currentAccount).getClientUserId()) {
            android.content.SharedPreferences maestroPrefs = ApplicationLoader.applicationContext.getSharedPreferences("maestro_mod_visuals", android.content.Context.MODE_PRIVATE);
            boolean maestroEnabled = maestroPrefs.getBoolean("enabled", true);
            boolean maestroShowStar = maestroPrefs.getBoolean("show_star", true);
            boolean maestroShowGift = maestroPrefs.getBoolean("show_gift", true);
            boolean maestroShowFrame = maestroPrefs.getBoolean("show_frame", true);
            boolean maestroAnimate = maestroPrefs.getBoolean("animate", true);
            String maestroGift = maestroPrefs.getString("gift", "🎁");
            if (maestroEnabled && (maestroShowStar || maestroShowGift || maestroShowFrame)) {
                android.widget.TextView maestroBadge = new android.widget.TextView(context);
                String maestroMark = (maestroShowStar ? "★ " : "") + (maestroShowGift ? maestroGift : "");
                if (maestroMark.length() == 0 && maestroShowFrame) maestroMark = "✦";
                maestroBadge.setText(maestroMark);
                maestroBadge.setTextSize(17);
                maestroBadge.setGravity(android.view.Gravity.CENTER);
                maestroBadge.setTextColor(android.graphics.Color.WHITE);
                maestroBadge.setPadding(dp(7), dp(3), dp(7), dp(3));
                maestroBadge.setBackground(Theme.createRoundRectDrawable(dp(18), 0xFF7137D8));
                avatarContainer.addView(maestroBadge, LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, 28, android.view.Gravity.BOTTOM | android.view.Gravity.RIGHT, 0, 0, -5, -5));
                if (maestroAnimate) {
                    maestroBadge.setScaleX(0.92f);
                    maestroBadge.setScaleY(0.92f);
                    maestroBadge.animate().scaleX(1.08f).scaleY(1.08f).setDuration(850).withEndAction(() ->
                        maestroBadge.animate().scaleX(0.92f).scaleY(0.92f).setDuration(850).start()
                    ).start();
                }
            }
        }'''
if "MAESTRO MOD: local-only profile decoration" not in profile_source:
    if profile_anchor not in profile_source:
        raise SystemExit("Could not locate profile avatar insertion point; refusing unsafe patch.")
    profile_source = profile_source.replace(profile_anchor, profile_patch, 1)
    profile.write_text(profile_source, encoding="utf-8")

java = r'''package org.telegram.ui;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Typeface;
import android.view.Gravity;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Switch;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.R;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;

public class MaestroModSettingsActivity extends BaseFragment {
    private SharedPreferences prefs;

    @Override
    protected boolean useSimpleActionBar() { return true; }

    @Override
    public View createView(Context context) {
        setHasOwnBackground(true);
        prefs = ApplicationLoader.applicationContext.getSharedPreferences("maestro_mod_visuals", Context.MODE_PRIVATE);
        simpleActionBar.setBackButtonImage(R.drawable.ic_ab_back);
        simpleActionBar.setTitle(LocaleController.getString(R.string.MaestroModTitle));
        simpleActionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
            @Override public void onItemClick(int id) { if (id == -1) finishFragment(); }
        });

        LinearLayout root = new LinearLayout(context);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(18), AndroidUtilities.dp(16), AndroidUtilities.dp(24));
        root.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundGray));

        TextView heading = new TextView(context);
        heading.setText("ТВОЙ ЛОКАЛЬНЫЙ СТИЛЬ");
        heading.setTextColor(0xFF9B6BFF);
        heading.setTextSize(18);
        heading.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        heading.setPadding(AndroidUtilities.dp(8), AndroidUtilities.dp(8), AndroidUtilities.dp(8), AndroidUtilities.dp(14));
        root.addView(heading, new LinearLayout.LayoutParams(-1, -2));

        addSwitch(root, context, "Включить оформление MAESTRO", "enabled", true);
        addSwitch(root, context, "Визуальная звезда", "show_star", true);
        addSwitch(root, context, "Визуальный подарок", "show_gift", true);
        addSwitch(root, context, "Рамка профиля", "show_frame", true);
        addSwitch(root, context, "Мягкая анимация украшений", "animate", true);

        addButton(root, context, "🎁  Подарок: классический", "🎁");
        addButton(root, context, "💎  Подарок: кристалл", "💎");
        addButton(root, context, "🌟  Подарок: сияние", "🌟");
        addButton(root, context, "🪄  Подарок: магия", "🪄");

        TextView note = new TextView(context);
        note.setText("Украшения отображаются только в MAESTRO MOD на этом устройстве. Они не отправляют подарки, не списывают Stars и не меняют твой профиль на серверах Telegram. Настоящие подарки и Stars остаются в официальных разделах Telegram.");
        note.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText2));
        note.setTextSize(13);
        note.setPadding(AndroidUtilities.dp(8), AndroidUtilities.dp(16), AndroidUtilities.dp(8), AndroidUtilities.dp(8));
        root.addView(note, new LinearLayout.LayoutParams(-1, -2));

        fragmentView = root;
        return fragmentView;
    }

    private void addSwitch(LinearLayout root, Context context, String label, String key, boolean fallback) {
        LinearLayout row = new LinearLayout(context);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10));
        row.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(12), Theme.getColor(Theme.key_windowBackgroundWhite)));
        TextView title = new TextView(context);
        title.setText(label);
        title.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
        title.setTextSize(15);
        row.addView(title, new LinearLayout.LayoutParams(0, -2, 1));
        Switch toggle = new Switch(context);
        toggle.setChecked(prefs.getBoolean(key, fallback));
        toggle.setOnCheckedChangeListener((button, checked) -> prefs.edit().putBoolean(key, checked).apply());
        row.addView(toggle, new LinearLayout.LayoutParams(-2, -2));
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(-1, -2);
        params.bottomMargin = AndroidUtilities.dp(8);
        root.addView(row, params);
    }

    private void addButton(LinearLayout root, Context context, String label, String value) {
        TextView button = new TextView(context);
        button.setText(label);
        button.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
        button.setTextSize(15);
        button.setGravity(Gravity.CENTER_VERTICAL);
        button.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(13), AndroidUtilities.dp(14), AndroidUtilities.dp(13));
        button.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(12), Theme.getColor(Theme.key_windowBackgroundWhite)));
        button.setOnClickListener(v -> {
            prefs.edit().putString("gift", value).apply();
            android.widget.Toast.makeText(context, "Украшение выбрано. Открой свой профиль заново.", android.widget.Toast.LENGTH_SHORT).show();
        });
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(-1, -2);
        params.bottomMargin = AndroidUtilities.dp(7);
        root.addView(button, params);
    }
}
'''
activity.write_text(java, encoding="utf-8")
print("Applied MAESTRO MOD local-only profile decorations.")
