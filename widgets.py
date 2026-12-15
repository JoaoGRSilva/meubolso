#!/usr/bin/env python3
"""Adiciona 3 widgets (Lancar compra, Faturas, Balanco) ao projeto Android gerado pelo Capacitor.
Roda no GitHub Actions depois de `npx cap add android`."""
import os, re, sys

ROOT = os.path.join('android', 'app', 'src', 'main')
JAVA = os.path.join(ROOT, 'java', 'br', 'meubolso', 'app')
RES = os.path.join(ROOT, 'res')

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

# ---------------- Java ----------------
w(os.path.join(JAVA, 'MainActivity.java'), '''package br.meubolso.app;

import android.content.Intent;
import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(WidgetBridgePlugin.class);
        super.onCreate(savedInstanceState);
        handle(getIntent());
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        handle(intent);
    }

    private void handle(Intent i) {
        if (i != null && i.hasExtra("meubolso_action")) {
            WidgetBridgePlugin.pending = i.getStringExtra("meubolso_action");
            i.removeExtra("meubolso_action");
        }
    }
}
''')

w(os.path.join(JAVA, 'WidgetBridgePlugin.java'), '''package br.meubolso.app;

import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.SharedPreferences;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "WidgetBridge")
public class WidgetBridgePlugin extends Plugin {
    public static String pending = null;

    @PluginMethod
    public void save(PluginCall call) {
        Context ctx = getContext();
        SharedPreferences.Editor ed = ctx.getSharedPreferences("meubolso_widgets", Context.MODE_PRIVATE).edit();
        String bal = call.getString("bal");
        String fat = call.getString("fat");
        if (bal != null) ed.putString("bal", bal);
        if (fat != null) ed.putString("fat", fat);
        ed.apply();
        try {
            AppWidgetManager m = AppWidgetManager.getInstance(ctx);
            int[] a = m.getAppWidgetIds(new ComponentName(ctx, FaturasWidget.class));
            if (a.length > 0) FaturasWidget.update(ctx, m, a);
            int[] b = m.getAppWidgetIds(new ComponentName(ctx, BalancoWidget.class));
            if (b.length > 0) BalancoWidget.update(ctx, m, b);
        } catch (Exception e) {
            // ignora
        }
        call.resolve();
    }

    @PluginMethod
    public void getLaunchAction(PluginCall call) {
        JSObject r = new JSObject();
        r.put("action", pending == null ? "" : pending);
        pending = null;
        call.resolve(r);
    }
}
''')

w(os.path.join(JAVA, 'WUtil.java'), '''package br.meubolso.app;

import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import org.json.JSONObject;

public class WUtil {
    public static PendingIntent openApp(Context ctx, String action, int req) {
        Intent i = new Intent(ctx, MainActivity.class);
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        if (action != null) i.putExtra("meubolso_action", action);
        return PendingIntent.getActivity(ctx, req, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    public static JSONObject get(Context ctx, String key) {
        try {
            String s = ctx.getSharedPreferences("meubolso_widgets", Context.MODE_PRIVATE).getString(key, null);
            return s == null ? null : new JSONObject(s);
        } catch (Exception e) {
            return null;
        }
    }
}
''')

w(os.path.join(JAVA, 'AddWidget.java'), '''package br.meubolso.app;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.widget.RemoteViews;

public class AddWidget extends AppWidgetProvider {
    @Override
    public void onUpdate(Context ctx, AppWidgetManager m, int[] ids) {
        for (int id : ids) {
            RemoteViews v = new RemoteViews(ctx.getPackageName(), R.layout.widget_add);
            v.setOnClickPendingIntent(R.id.root, WUtil.openApp(ctx, "add", 1));
            m.updateAppWidget(id, v);
        }
    }
}
''')

w(os.path.join(JAVA, 'FaturasWidget.java'), '''package br.meubolso.app;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;

public class FaturasWidget extends AppWidgetProvider {
    @Override
    public void onUpdate(Context ctx, AppWidgetManager m, int[] ids) {
        update(ctx, m, ids);
    }

    public static void update(Context ctx, AppWidgetManager m, int[] ids) {
        JSONObject o = WUtil.get(ctx, "fat");
        String title = "Faturas";
        JSONArray lines = null;
        if (o != null) {
            title = o.optString("title", "Faturas");
            lines = o.optJSONArray("lines");
        }
        int[] tv = {R.id.l1, R.id.l2, R.id.l3, R.id.l4};
        for (int id : ids) {
            RemoteViews v = new RemoteViews(ctx.getPackageName(), R.layout.widget_faturas);
            v.setTextViewText(R.id.title, title);
            for (int i = 0; i < tv.length; i++) {
                String s = "";
                if (lines != null && i < lines.length()) s = lines.optString(i, "");
                else if (lines == null && i == 0) s = "Abra o app para atualizar";
                v.setTextViewText(tv[i], s);
                v.setViewVisibility(tv[i], s.isEmpty() ? View.GONE : View.VISIBLE);
            }
            v.setOnClickPendingIntent(R.id.root, WUtil.openApp(ctx, null, 2));
            m.updateAppWidget(id, v);
        }
    }
}
''')

w(os.path.join(JAVA, 'BalancoWidget.java'), '''package br.meubolso.app;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.widget.RemoteViews;
import org.json.JSONObject;

public class BalancoWidget extends AppWidgetProvider {
    @Override
    public void onUpdate(Context ctx, AppWidgetManager m, int[] ids) {
        update(ctx, m, ids);
    }

    public static void update(Context ctx, AppWidgetManager m, int[] ids) {
        JSONObject o = WUtil.get(ctx, "bal");
        String title = "Balanço do mês";
        String big = "--";
        String l1 = "Abra o app para atualizar";
        String l2 = "";
        if (o != null) {
            title = o.optString("title", title);
            big = o.optString("big", big);
            l1 = o.optString("l1", "");
            l2 = o.optString("l2", "");
        }
        for (int id : ids) {
            RemoteViews v = new RemoteViews(ctx.getPackageName(), R.layout.widget_balanco);
            v.setTextViewText(R.id.title, title);
            v.setTextViewText(R.id.big, big);
            v.setTextViewText(R.id.l1, l1);
            v.setTextViewText(R.id.l2, l2);
            v.setOnClickPendingIntent(R.id.root, WUtil.openApp(ctx, null, 3));
            m.updateAppWidget(id, v);
        }
    }
}
''')

# ---------------- Recursos ----------------
w(os.path.join(RES, 'drawable', 'widget_bg.xml'), '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#FF1A1726" />
    <corners android:radius="24dp" />
</shape>
''')
w(os.path.join(RES, 'drawable', 'widget_bg_accent.xml'), '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#FFB8A4FF" />
    <corners android:radius="24dp" />
</shape>
''')

w(os.path.join(RES, 'layout', 'widget_add.xml'), '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/widget_bg_accent"
    android:gravity="center"
    android:orientation="vertical"
    android:padding="12dp">

    <TextView
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="+"
        android:textColor="#FF1B1040"
        android:textSize="30sp"
        android:textStyle="bold" />

    <TextView
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Lançar compra"
        android:textColor="#FF1B1040"
        android:textSize="14sp"
        android:textStyle="bold" />
</LinearLayout>
''')

w(os.path.join(RES, 'layout', 'widget_faturas.xml'), '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/widget_bg"
    android:orientation="vertical"
    android:padding="16dp">

    <TextView
        android:id="@+id/title"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:maxLines="1"
        android:text="Faturas"
        android:textColor="#FFB8A4FF"
        android:textSize="13sp"
        android:textStyle="bold" />

    <TextView
        android:id="@+id/l1"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="8dp"
        android:maxLines="1"
        android:textColor="#FFEEEAF8"
        android:textSize="16sp"
        android:textStyle="bold" />

    <TextView
        android:id="@+id/l2"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:maxLines="1"
        android:textColor="#FFA59DBD"
        android:textSize="12sp" />

    <TextView
        android:id="@+id/l3"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="6dp"
        android:maxLines="1"
        android:textColor="#FFEEEAF8"
        android:textSize="16sp"
        android:textStyle="bold" />

    <TextView
        android:id="@+id/l4"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:maxLines="1"
        android:textColor="#FFA59DBD"
        android:textSize="12sp" />
</LinearLayout>
''')

w(os.path.join(RES, 'layout', 'widget_balanco.xml'), '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/widget_bg"
    android:orientation="vertical"
    android:padding="16dp">

    <TextView
        android:id="@+id/title"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:maxLines="1"
        android:text="Balanço do mês"
        android:textColor="#FFB8A4FF"
        android:textSize="13sp"
        android:textStyle="bold" />

    <TextView
        android:id="@+id/big"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="6dp"
        android:maxLines="1"
        android:text="--"
        android:textColor="#FFEEEAF8"
        android:textSize="28sp"
        android:textStyle="bold" />

    <TextView
        android:id="@+id/l1"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
        android:maxLines="1"
        android:textColor="#FFA59DBD"
        android:textSize="13sp" />

    <TextView
        android:id="@+id/l2"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:maxLines="1"
        android:textColor="#FFA59DBD"
        android:textSize="13sp" />
</LinearLayout>
''')

def info(name, layout, minw, minh, resize):
    w(os.path.join(RES, 'xml', name + '.xml'), '''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:initialLayout="@layout/%s"
    android:minWidth="%sdp"
    android:minHeight="%sdp"
    android:resizeMode="%s"
    android:updatePeriodMillis="0"
    android:widgetCategory="home_screen" />
''' % (layout, minw, minh, resize))

info('widget_add_info', 'widget_add', 110, 70, 'none')
info('widget_faturas_info', 'widget_faturas', 250, 110, 'horizontal|vertical')
info('widget_balanco_info', 'widget_balanco', 250, 110, 'horizontal|vertical')

# ---------------- Manifest ----------------
mp = os.path.join(ROOT, 'AndroidManifest.xml')
m = open(mp, encoding='utf-8').read()
if 'AddWidget' not in m:
    def rec(cls, label, info_name):
        return '''
        <receiver android:name=".%s" android:exported="true" android:label="%s">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data android:name="android.appwidget.provider" android:resource="@xml/%s" />
        </receiver>''' % (cls, label, info_name)
    block = rec('AddWidget', 'Lançar compra', 'widget_add_info') + rec('FaturasWidget', 'Faturas', 'widget_faturas_info') + rec('BalancoWidget', 'Balanço do mês', 'widget_balanco_info') + '\n'
    assert '</application>' in m, 'AndroidManifest sem </application>'
    m = m.replace('</application>', block + '    </application>', 1)
    open(mp, 'w', encoding='utf-8').write(m)
print('Widgets adicionados.')
