// HUB görev belgeleri için ortak docx-js yardımcıları.
// proje_kur.py bu dosyayı projenin betik/ klasörüne kopyalar; ayarlar yanındaki proje.json'dan okunur.
// Çalıştırma: export NODE_PATH="$(npm root -g)"; node betik/03_bir_belge_uret.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, Footer, AlignmentType,
  LevelFormat, HeadingLevel, BorderStyle, WidthType, ShadingType, PageNumber,
} = require("docx");

const KOK = path.resolve(__dirname, "..");
const PROJE = JSON.parse(fs.readFileSync(path.join(__dirname, "proje.json"), "utf8"));
// proje.json: { kurumSatiri, hazirlayan, hitap, onek, tarih:"GG-AA-YYYY", tarihUzun:"17 Aralık 2026" }
const GEN = 9298; // A4, sağ-sol 2,3 cm: tablo sütun genişliklerinin toplamı bu olmalı
const FONT = "Arial";

// Metindeki her sayıyı veriyle karşılaştır; uyuşmazlıkta belge üretilmez.
function iddia(kosul, ileti) { if (!kosul) throw new Error("Veri metinle uyuşmuyor: " + ileti); }

// veri/ altındaki JSON'u oku (belgedeki sayılar buradan gelir, elle yazılmaz).
const veri = (ad) => JSON.parse(fs.readFileSync(path.join(KOK, "veri", ad), "utf8"));

const P = (t, o = {}) => new Paragraph({
  spacing: { after: o.after ?? 120, before: o.before ?? 0 }, keepNext: o.keepNext, alignment: o.align,
  children: [new TextRun({ text: t, font: FONT, size: o.size ?? 22, bold: o.bold, italics: o.italics })],
});
const H = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, keepNext: true, children: [new TextRun({ text: t, font: FONT })] });
const M = (t) => new Paragraph({ numbering: { reference: "madde", level: 0 }, spacing: { after: 60 },
  children: [new TextRun({ text: t, font: FONT, size: 22 })] });
// N(metin, grup): aynı grup numarası saymayı sürdürür; yeni bir liste için yeni grup numarası ver.
const N = (t, grup = 0) => new Paragraph({ numbering: { reference: "sira", level: 0, instance: grup }, spacing: { after: 80 },
  children: [new TextRun({ text: t, font: FONT, size: 22 })] });

const kenar = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
const kenarlar = { top: kenar, bottom: kenar, left: kenar, right: kenar };
function hucre(t, w, o = {}) {
  return new TableCell({
    borders: kenarlar, width: { size: w, type: WidthType.DXA },
    shading: o.baslik ? { fill: "EDEDED", type: ShadingType.CLEAR } : undefined,
    margins: { top: 60, bottom: 60, left: 90, right: 90 },
    // Başlık hücresi keepNext: başlık satırı sayfa sonunda yalnız kalırsa LibreOffice PDF'inde tablo gövdesi kaybolur.
    children: [new Paragraph({ spacing: { after: 0 }, keepNext: o.baslik || o.bagla, alignment: o.sag ? AlignmentType.RIGHT : AlignmentType.LEFT,
      children: [new TextRun({ text: String(t), font: FONT, size: o.punto ?? 19, bold: o.baslik })] })],
  });
}
// tablo(başlıklar, satırlar, sütun genişlikleri, {sag:[sağa yaslı sütunlar], punto, butun:true → tablo bölünmesin})
// Tablodan önceki açıklama paragrafına { keepNext: true } ver; yoksa açıklama bir sayfada, tablo ötekinde kalır.
function tablo(basliklar, satirlar, gen, o = {}) {
  iddia(gen.reduce((a, b) => a + b, 0) === GEN, "tablo genişliği " + basliklar.join("|"));
  iddia(basliklar.length === gen.length, "başlık sayısı sütun sayısına eşit değil: " + basliklar.join("|"));
  satirlar.forEach((s, i) => iddia(s.length === gen.length, `satır ${i + 1} sütun sayısı ${s.length}, beklenen ${gen.length}: ` + basliklar.join("|")));
  const sag = o.sag || [];
  const rows = [new TableRow({ tableHeader: true, cantSplit: true,
    children: basliklar.map((b, j) => hucre(b, gen[j], { baslik: true, punto: o.punto, sag: sag.includes(j) })) })];
  satirlar.forEach((s, i) => rows.push(new TableRow({ cantSplit: true,
    children: s.map((x, j) => hucre(x, gen[j], { punto: o.punto, sag: sag.includes(j), bagla: o.butun && i < satirlar.length - 1 })) })));
  return [new Table({ width: { size: GEN, type: WidthType.DXA }, columnWidths: gen, rows }),
    new Paragraph({ spacing: { after: 100 }, children: [new TextRun({ text: " ", size: 8 })] })];
}

// Dosya adı: <Onek>_<Konu>_<GG-AA-YYYY>.docx  (konu: Türkçe karaktersiz, alt çizgili)
const dosyaAdi = (konu) => {
  iddia(/^[A-Za-z0-9_-]+$/.test(konu), "dosya adı konusu yalnız harf, rakam, _ ve - içerir: " + konu);
  return `${PROJE.onek}_${konu}_${PROJE.tarih}.docx`;
};

// Belgenin başı: kurum satırı, başlık, alt satırlar (dönem gibi), tarih, hazırlayan, hitap.
function basHeader(c, baslik, altSatirlar = []) {
  const alt = [...altSatirlar, PROJE.tarihUzun, "Hazırlayan: " + PROJE.hazirlayan];
  c.push(P(PROJE.kurumSatiri, { size: 19, after: 200 }));
  c.push(P(baslik, { size: 28, bold: true, after: 80 }));
  alt.forEach((s, i) => c.push(P(s, { after: i === alt.length - 1 ? 240 : 0 })));
  c.push(P(PROJE.hitap));
}

// Belgenin sonu.
function imza(c) {
  c.push(P("Bilgilerinize arz ederim.", { before: 200, keepNext: true }));
  c.push(P(PROJE.hazirlayan));
}

function kaydet(ad, baslik, c) {
  const doc = new Document({
    creator: PROJE.hazirlayan.replace(/^(Prof\.|Doç\.|Dr\.|Öğr\.|Gör\.|Arş\.|Üyesi|\s)+/g, "").trim(), title: baslik,
    styles: {
      default: { document: { run: { font: FONT, size: 22 } } },
      paragraphStyles: [{ id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, font: FONT, color: "000000" },
        paragraph: { spacing: { before: 240, after: 80 }, outlineLevel: 0 } }],
    },
    numbering: { config: [
      { reference: "madde", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 500, hanging: 280 } } } }] },
      { reference: "sira", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 500, hanging: 340 } } } }] },
    ] },
    sections: [{
      properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1304, right: 1304 } } },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
        children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18 })] })] }) },
      children: c,
    }],
  });
  const cikti = path.join(KOK, "teslim", ad);
  return Packer.toBuffer(doc).then((b) => { fs.writeFileSync(cikti, b); console.log(ad); });
}

module.exports = { KOK, PROJE, GEN, FONT, iddia, veri, P, H, M, N, hucre, tablo, dosyaAdi, basHeader, imza, kaydet };
