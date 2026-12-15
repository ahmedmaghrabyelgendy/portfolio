# 5 فيديوهات موشن شرح — زي عينة العزل (2026-12-15)

موشن جرافيك متحرك مرسوم بالكود (دياجرام حي بيتحرك كل ثانية، مش صور ثابتة)،
تعليق صوتي مصري بـ Gemini (صوت مختلف لكل فيديو)، كابشن عربي متزامن مع كل جملة،
من غير موسيقى ومن غير أشخاص. 1280×720، ونسخة -small ‏960×540 faststart هي الأساسية للتسليم.

| # | الفيديو | المدة | الصوت | التحقق |
|---|---------|-------|-------|--------|
| 1 | إزاي التكييف بيبرّد؟ | 42.3s | Puck | decode 0 أخطاء، mean -16.1dB |
| 2 | إزاي الألواح الشمسية بتولّد كهربا؟ | 44.0s | Achird | decode 0، mean -16.4dB |
| 3 | إزاي تنقية المياه بتشتغل؟ | 46.9s | Algieba | decode 0، mean -16.9dB |
| 4 | إزاي بطارية الليثيوم بتتشحن؟ | 43.1s | Fenrir | decode 0، mean -16.0dB |
| 5 | إزاي الإنترنت بيوصل لبيتك؟ | 45.1s | Charon | decode 0، mean -16.0dB |

كل فيديو 7 مشاهد، كل مشهد على جملة من التعليق (تقسيم الصوت عند فواصل الصمت)،
وفريمات كل فيديو اتفحصت بصريًا واتصلحت الملاحظات قبل التسليم.
الحركة متحققة بفرق فريمات فعلي. الأغلفة: *-cover.png. السكربتات: scripts.json.
المحرك: engine.py + scenes.py + render.py (قابل لإعادة الاستخدام لمواضيع جديدة).

ملحوظة صدق: دي موشن جرافيك مرسوم، مش فوتيج حقيقي ولا تصوير — تتقدم كده بالظبط.
وافق عليها أحمد 2026-12-16 («الفيديوهات كويسه») واترفعت Drive anyone-with-link واتربطت في GitHub والمنصة.

## روابط Drive
- التكييف: https://drive.google.com/file/d/16x_yyTVkRHl34X_T7asIbqo8vmY7Zf7e/view?usp=drivesdk
- الألواح الشمسية: https://drive.google.com/file/d/1Vzu_pw_4A9xvPpR4py9tjmke5Q3ONpgn/view?usp=drivesdk
- تنقية المياه: https://drive.google.com/file/d/1YIOYexg14shyug-8_gncGHHpFMUsEBa3/view?usp=drivesdk
- بطارية الليثيوم: https://drive.google.com/file/d/1xhCt-5Mk4hO6GisHHouKv9aNi5Mjwqgp/view?usp=drivesdk
- الإنترنت: https://drive.google.com/file/d/10t2BaV7HTd3Y1tqknMew3mo0EbkqSFyh/view?usp=drivesdk
