// The guide in other languages: the words round the captions. What the guide itself says lies with the place, in <place>/<language>/guide.json;
// its name, dates and first words in place.json, under guide.also. A place without a word here, or a card without a translation, stays English.
export const TONGUES = {
  fa: {
    dir: 'rtl', num: n => n.toLocaleString('fa-IR', { useGrouping: false }),
    'Walk with the guide': 'با راهنما قدم بزنید', 'Walk freely': 'آزادانه بگردید', 'Walk through': 'قدم زدن در', 'Back': 'قبلی', 'Next': 'بعدی', 'Walk on freely': 'گردش آزاد', 'Go on': 'ادامه', 'Pause': 'مکث', 'Read instead': 'خواندن متن', 'Hear the guide': 'شنیدن راهنما',
    'of': 'از', 'You are walking freely.': 'آزادانه می‌گردید.', 'Back to the guide': 'بازگشت به راهنما', 'Turn sound on': 'روشن کردن صدا', 'Turn sound off': 'خاموش کردن صدا',
    'Hide the text': 'پنهان کردن متن', 'Show the text': 'نمایش متن', 'On the way there.': 'در راه رسیدن به آنجاییم.', 'Skip the walk': 'رد کردن مسیر', 'Start from the beginning': 'شروع از ابتدا', 'Go on from': 'ادامه از', 'part': 'بخش',
    'You chose to read last time, so the guide shows its words in writing. Tap “Hear the guide” to listen.': 'دفعهٔ پیش خواندن را انتخاب کردید، پس راهنما متن را نشان می‌دهد. برای شنیدن، «شنیدن راهنما» را بزنید.',
    parts: n => `راهنما ${n.toLocaleString('fa-IR')} بخش دارد.`,
    says: 'راهنما سخن می‌گوید و راه را نشان می‌دهد. هر وقت بخواهید می‌توانید مکث کنید، متن را بخوانید یا خودتان بگردید. متن را صدایی رایانه‌ای می‌خواند؛ ترجمه از ماست و هنوز ویراستاری فارسی‌زبان آن را بررسی نکرده است. برچسب‌ها و کارت‌های دیگر به انگلیسی است.',
  },
};
