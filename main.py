import flet as ft
import pandas as pd
import os

def main(page: ft.Page):
    page.title = "Orman Saha Takip"
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.padding = 15
    page.theme_mode = ft.ThemeMode.LIGHT

    # Veri setini yükle (Örnek Excel dosyası)
    global df
    veri_dosyasi = "orman_veri.xlsx"
    if os.path.exists(veri_dosyasi):
        df = pd.read_excel(veri_dosyasi)
    else:
        # Dosya yoksa test için boş bir şablon oluştur
        df = pd.DataFrame(columns=["Barkod", "Agac_Turu", "Hacim"])

    # Arayüz Bileşenleri
    info_text = ft.Text("El terminali ile barkod okutun...", size=16, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_900)
    
    # Ekleme / Çıkarma Modu Switch'i
    mode_switch = ft.Switch(
        label="Çıkarma Modu (Aktif: Listeden Düş / Pasif: Ekle)", 
        value=False,
        active_color=ft.colors.RED_700
    )

    # Tablo (Son okutulanları görmek için)
    table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Barkod")),
            ft.DataColumn(ft.Text("Tür")),
            ft.DataColumn(ft.Text("Hacim")),
        ],
        rows=[]
    )

    def tabloyu_guncelle():
        table.rows.clear()
        # Son eklenen/işlem gören son 10 kaydı göster
        for _, row in df.tail(10).iterrows():
            table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(row.get("Barkod", "")))),
                        ft.DataCell(ft.Text(str(row.get("Agac_Turu", "")))),
                        ft.DataCell(ft.Text(str(row.get("Hacim", "")))),
                    ]
                )
            )
        page.update()

    def barkod_islem(e):
        global df
        barkod = txt_barkod.value.strip()
        if not barkod:
            return

        cikis_modu = mode_switch.value

        if cikis_modu:
            # Çıkarma İşlemi
            if barkod in df["Barkod"].astype(str).values:
                df = df[df["Barkod"].astype(str) != barkod]
                info_text.value = f"ÇIKARILDI: {barkod}"
                info_text.color = ft.colors.RED_700
            else:
                info_text.value = f"HATA: {barkod} listede yok!"
                info_text.color = ft.colors.ORANGE_800
        else:
            # Ekleme / Okutma İşlemi
            yeni_kayit = pd.DataFrame([{"Barkod": barkod, "Agac_Turu": "Çam", "Hacim": 0.35}])
            df = pd.concat([df, yeni_kayit], ignore_index=True)
            info_text.value = f"EKLENDİ: {barkod}"
            info_text.color = ft.colors.GREEN_700

        # DataFrame'i Excel'e kaydet
        df.to_excel(veri_dosyasi, index=False)
        
        # Giriş kutusunu temizle ve odaklan
        txt_barkod.value = ""
        tabloyu_guncelle()
        txt_barkod.focus()

    # Barkod Giriş Kutusu (El terminali tetiklemesi için on_submit)
    txt_barkod = ft.TextField(
        label="Barkod Okutun",
        prefix_icon=ft.icons.BARCODE_READER,
        text_size=18,
        autofocus=True,
        on_submit=barkod_islem
    )

    tabloyu_guncelle()

    # Sayfaya Elemanları Ekleme
    page.add(
        ft.Text("Orman Saha Takip (Mobil)", size=20, weight=ft.FontWeight.BOLD),
        mode_switch,
        ft.Divider(),
        txt_barkod,
        info_text,
        ft.Divider(),
        ft.Text("Son İşlem Görenler:", weight=ft.FontWeight.BOLD),
        ft.Column([table], scroll=ft.ScrollMode.AUTO, expand=True)
    )

if __name__ == "__main__":
    ft.run(main)
