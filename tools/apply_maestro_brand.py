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

# A compact hub that routes to Telegram's existing, real implementations.
java = r'''package org.telegram.ui;

import android.content.Context;
import android.graphics.Typeface;
import android.view.Gravity;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.BirthdayController;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.R;
import org.telegram.messenger.UserConfig;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Gifts.GiftRecipientSheet;
import org.telegram.ui.Stars.StarsIntroActivity;

public class MaestroModSettingsActivity extends BaseFragment {

    @Override
    protected boolean useSimpleActionBar() {
        return true;
    }

    @Override
    public View createView(Context context) {
        setHasOwnBackground(true);
        simpleActionBar.setBackButtonImage(R.drawable.ic_ab_back);
        simpleActionBar.setTitle(LocaleController.getString(R.string.MaestroModTitle));
        simpleActionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
            @Override
            public void onItemClick(int id) {
                if (id == -1) finishFragment();
            }
        });

        LinearLayout root = new LinearLayout(context);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(18), AndroidUtilities.dp(16), AndroidUtilities.dp(24));
        root.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundGray));

        TextView intro = new TextView(context);
        intro.setText(LocaleController.getString(R.string.MaestroModSubtitle));
        intro.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
        intro.setTextSize(20);
        intro.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        intro.setPadding(AndroidUtilities.dp(8), AndroidUtilities.dp(8), AndroidUtilities.dp(8), AndroidUtilities.dp(16));
        root.addView(intro, new LinearLayout.LayoutParams(-1, -2));

        addRow(root, context, R.string.MaestroModStars, R.string.MaestroModStarsInfo, v ->
            presentFragment(new StarsIntroActivity()));
        addRow(root, context, R.string.MaestroModGifts, R.string.MaestroModGiftsInfo, v ->
            GiftRecipientSheet.open(BirthdayController.getInstance(UserConfig.selectedAccount).getState()));
        addRow(root, context, R.string.MaestroModProfile, R.string.MaestroModProfileInfo, v ->
            presentFragment(new UserInfoActivity()));
        addRow(root, context, R.string.MaestroModTheme, R.string.MaestroModThemeInfo, v ->
            presentFragment(new ThemeActivity(ThemeActivity.THEME_TYPE_BASIC)));

        TextView notice = new TextView(context);
        notice.setText(LocaleController.getString(R.string.MaestroModNotice));
        notice.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText2));
        notice.setTextSize(13);
        notice.setGravity(Gravity.START);
        notice.setPadding(AndroidUtilities.dp(10), AndroidUtilities.dp(12), AndroidUtilities.dp(10), AndroidUtilities.dp(8));
        root.addView(notice, new LinearLayout.LayoutParams(-1, -2));

        fragmentView = root;
        return fragmentView;
    }

    private void addRow(LinearLayout root, Context context, int titleId, int subtitleId, View.OnClickListener listener) {
        LinearLayout card = new LinearLayout(context);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setClickable(true);
        card.setFocusable(true);
        card.setBackground(Theme.createRoundRectDrawable(AndroidUtilities.dp(14), Theme.getColor(Theme.key_windowBackgroundWhite)));
        card.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(14), AndroidUtilities.dp(16), AndroidUtilities.dp(14));
        card.setOnClickListener(listener);

        TextView title = new TextView(context);
        title.setText(LocaleController.getString(titleId));
        title.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
        title.setTextSize(16);
        title.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        card.addView(title, new LinearLayout.LayoutParams(-1, -2));

        TextView subtitle = new TextView(context);
        subtitle.setText(LocaleController.getString(subtitleId));
        subtitle.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText2));
        subtitle.setTextSize(13);
        LinearLayout.LayoutParams subtitleParams = new LinearLayout.LayoutParams(-1, -2);
        subtitleParams.topMargin = AndroidUtilities.dp(5);
        card.addView(subtitle, subtitleParams);

        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(-1, -2);
        params.bottomMargin = AndroidUtilities.dp(10);
        root.addView(card, params);
    }
}
'''
activity.write_text_text = None
activity.parent.mkdir(parents=True, exist_ok=True)
activity.write_text(java, encoding="utf-8")
print("Applied MAESTRO MOD settings hub.")
