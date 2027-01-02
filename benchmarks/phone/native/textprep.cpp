// Turns plain text into the numbers that Silero (ru) and Supertonic (el, en, es) read.
// The same as silero_ids() and numbers() in voice_bench.py, and for Russian also digits, signs and foreign letters.
#include "engine.h"

#include <cstdint>
#include <cstdio>
#include <map>
#include <unordered_map>

using std::string;
using U = std::u32string;

namespace {

U wide(const string &s) {
    U out;
    for (size_t i = 0; i < s.size();) {
        unsigned char c = s[i];
        int n = c < 0x80 ? 1 : c >> 5 == 6 ? 2 : c >> 4 == 14 ? 3 : c >> 3 == 30 ? 4 : 0;
        if (!n || i + n > s.size()) { i++; continue; }
        char32_t x = n == 1 ? c : c & (0x7F >> n);
        for (int k = 1; k < n; k++) x = x << 6 | (s[i + k] & 0x3F);
        out += x;
        i += n;
    }
    return out;
}

string narrow(const U &s) {
    string out;
    for (char32_t c : s) {
        if (c < 0x80) out += char(c);
        else if (c < 0x800) { out += char(0xC0 | c >> 6); out += char(0x80 | (c & 63)); }
        else if (c < 0x10000) { out += char(0xE0 | c >> 12); out += char(0x80 | (c >> 6 & 63)); out += char(0x80 | (c & 63)); }
        else { out += char(0xF0 | c >> 18); out += char(0x80 | (c >> 12 & 63)); out += char(0x80 | (c >> 6 & 63)); out += char(0x80 | (c & 63)); }
    }
    return out;
}

string slurp(const string &path) {
    FILE *f = fopen(path.c_str(), "rb");
    if (!f) throw std::runtime_error("cannot read " + path);
    fseek(f, 0, SEEK_END);
    string s(size_t(ftell(f)), '\0');
    rewind(f);
    size_t n = fread(&s[0], 1, s.size(), f);
    fclose(f);
    s.resize(n);
    return s;
}

// A letter and its NFKD form on every line, made with Python's unicodedata
const char *const NFKD =
    "\u00a0 \n¨ \u0308\nªa\n¯ \u0304\n²2\n³3\n´ \u0301\nµμ\n¸ \u0327\n¹1\nºo\n¼1⁄4\n½1⁄2\n¾3⁄4\nÀA\u0300\nÁA\u0301\nÂA\u0302\nÃA\u0303\nÄA\u0308\n"
    "ÅA\u030a\nÇC\u0327\nÈE\u0300\nÉE\u0301\nÊE\u0302\nËE\u0308\nÌI\u0300\nÍI\u0301\nÎI\u0302\nÏI\u0308\nÑN\u0303\nÒO\u0300\nÓO\u0301\nÔO\u0302\nÕO\u0303\n"
    "ÖO\u0308\nÙU\u0300\nÚU\u0301\nÛU\u0302\nÜU\u0308\nÝY\u0301\nàa\u0300\náa\u0301\nâa\u0302\nãa\u0303\näa\u0308\nåa\u030a\nçc\u0327\nèe\u0300\née\u0301\n"
    "êe\u0302\nëe\u0308\nìi\u0300\níi\u0301\nîi\u0302\nïi\u0308\nñn\u0303\nòo\u0300\nóo\u0301\nôo\u0302\nõo\u0303\nöo\u0308\nùu\u0300\núu\u0301\nûu\u0302\n"
    "üu\u0308\nýy\u0301\nÿy\u0308\nĀA\u0304\nāa\u0304\nĂA\u0306\năa\u0306\nĄA\u0328\nąa\u0328\nĆC\u0301\nćc\u0301\nĈC\u0302\nĉc\u0302\nĊC\u0307\nċc\u0307\n"
    "ČC\u030c\nčc\u030c\nĎD\u030c\nďd\u030c\nĒE\u0304\nēe\u0304\nĔE\u0306\nĕe\u0306\nĖE\u0307\nėe\u0307\nĘE\u0328\nęe\u0328\nĚE\u030c\něe\u030c\nĜG\u0302\n"
    "ĝg\u0302\nĞG\u0306\nğg\u0306\nĠG\u0307\nġg\u0307\nĢG\u0327\nģg\u0327\nĤH\u0302\nĥh\u0302\nĨI\u0303\nĩi\u0303\nĪI\u0304\nīi\u0304\nĬI\u0306\nĭi\u0306\n"
    "ĮI\u0328\nįi\u0328\nİI\u0307\nĲIJ\nĳij\nĴJ\u0302\nĵj\u0302\nĶK\u0327\nķk\u0327\nĹL\u0301\nĺl\u0301\nĻL\u0327\nļl\u0327\nĽL\u030c\nľl\u030c\nĿL·\nŀl·\n"
    "ŃN\u0301\nńn\u0301\nŅN\u0327\nņn\u0327\nŇN\u030c\nňn\u030c\nŉʼn\nŌO\u0304\nōo\u0304\nŎO\u0306\nŏo\u0306\nŐO\u030b\nőo\u030b\nŔR\u0301\nŕr\u0301\n"
    "ŖR\u0327\nŗr\u0327\nŘR\u030c\nřr\u030c\nŚS\u0301\nśs\u0301\nŜS\u0302\nŝs\u0302\nŞS\u0327\nşs\u0327\nŠS\u030c\nšs\u030c\nŢT\u0327\nţt\u0327\nŤT\u030c\n"
    "ťt\u030c\nŨU\u0303\nũu\u0303\nŪU\u0304\nūu\u0304\nŬU\u0306\nŭu\u0306\nŮU\u030a\nůu\u030a\nŰU\u030b\nűu\u030b\nŲU\u0328\nųu\u0328\nŴW\u0302\nŵw\u0302\n"
    "ŶY\u0302\nŷy\u0302\nŸY\u0308\nŹZ\u0301\nźz\u0301\nŻZ\u0307\nżz\u0307\nŽZ\u030c\nžz\u030c\nſs\n΄ \u0301\n΅ \u0308\u0301\nΆΑ\u0301\n··\nΈΕ\u0301\n"
    "ΉΗ\u0301\nΊΙ\u0301\nΌΟ\u0301\nΎΥ\u0301\nΏΩ\u0301\nΐι\u0308\u0301\nΪΙ\u0308\nΫΥ\u0308\nάα\u0301\nέε\u0301\nήη\u0301\nίι\u0301\nΰυ\u0308\u0301\n"
    "ϊι\u0308\nϋυ\u0308\nόο\u0301\nύυ\u0301\nώω\u0301\n\u2000 \n\u2001 \n\u2002 \n\u2003 \n\u2004 \n\u2005 \n\u2006 \n\u2007 \n\u2008 \n\u2009 \n\u200a \n"
    "‑‐\n‗ \u0333\n․.\n‥..\n…...\n\u202f \n″′′\n™TM\n";

const U *decomposed(char32_t c) {
    static const auto table = [] {
        std::unordered_map<char32_t, U> t;
        U all = wide(NFKD);
        for (size_t i = 0, end; i < all.size(); i = end + 1) {
            end = all.find(U'\n', i);
            t.emplace(all[i], all.substr(i + 1, end - i - 1));
        }
        return t;
    }();
    auto it = table.find(c);
    return it == table.end() ? nullptr : &it->second;
}

bool digit(char32_t c) { return c >= '0' && c <= '9'; }
bool space(char32_t c) { return c == ' ' || c == '\n' || c == '\t' || c == '\r'; }
bool russian(char32_t c) { return (c >= U'а' && c <= U'я') || c == U'ё'; }
bool combining(char32_t c) { return c >= 0x300 && c < 0x370; }
char32_t lower(char32_t c) {
    if ((c >= 'A' && c <= 'Z') || (c >= U'А' && c <= U'Я') || (c >= U'Α' && c <= U'Ω')) return c + 32;
    return c >= 0x400 && c < 0x410 ? c + 80 : c;
}
bool starts(const U &s, size_t at, const U &what) {
    for (size_t i = 0; i < what.size(); i++) if (at + i >= s.size() || lower(s[at + i]) != what[i]) return false;
    return true;
}

// ---- Russian numbers

// Which form goes with n: 0 рубль, 1 рубля, 2 рублей
int form(uint64_t n) {
    if (n % 100 >= 11 && n % 100 <= 14) return 2;
    return n % 10 == 1 ? 0 : n % 10 >= 2 && n % 10 <= 4 ? 1 : 2;
}
struct Word { U forms[3]; bool she = false; };

const U UNITS[] = {U"ноль", U"один", U"два", U"три", U"четыре", U"пять", U"шесть", U"семь", U"восемь", U"девять", U"десять", U"одиннадцать", U"двенадцать", U"тринадцать",
                   U"четырнадцать", U"пятнадцать", U"шестнадцать", U"семнадцать", U"восемнадцать", U"девятнадцать"};
const U TENS[] = {U"", U"", U"двадцать", U"тридцать", U"сорок", U"пятьдесят", U"шестьдесят", U"семьдесят", U"восемьдесят", U"девяносто"};
const U HUNDREDS[] = {U"", U"сто", U"двести", U"триста", U"четыреста", U"пятьсот", U"шестьсот", U"семьсот", U"восемьсот", U"девятьсот"};
const Word SCALES[] = {{}, {{U"тысяча", U"тысячи", U"тысяч"}, true}, {{U"миллион", U"миллиона", U"миллионов"}}, {{U"миллиард", U"миллиарда", U"миллиардов"}}};
const U DAYS[] = {U"", U"первого", U"второго", U"третьего", U"четвёртого", U"пятого", U"шестого", U"седьмого", U"восьмого", U"девятого", U"десятого", U"одиннадцатого", U"двенадцатого",
                  U"тринадцатого", U"четырнадцатого", U"пятнадцатого", U"шестнадцатого", U"семнадцатого", U"восемнадцатого", U"девятнадцатого", U"двадцатого"};

const U MONTHS[] = {U"января", U"февраля", U"марта", U"апреля", U"мая", U"июня", U"июля", U"августа", U"сентября", U"октября", U"ноября", U"декабря"};
U day(uint64_t n) { return n <= 20 ? DAYS[n] : n == 30 ? U"тридцатого" : (n < 30 ? U"двадцать " : U"тридцать ") + DAYS[n % 10]; }

void join(U &to, const U &word) {
    if (word.empty()) return;
    if (!to.empty()) to += U' ';
    to += word;
}

U cardinal(uint64_t n, bool she) {
    if (!n) return UNITS[0];
    U out;
    uint64_t size = 1000000000;
    for (int i = 3; i >= 0; i--, size /= 1000) {
        int part = int(n / size % 1000), rest = part % 100;
        if (!part) continue;
        join(out, HUNDREDS[part / 100]);
        if (rest >= 20) { join(out, TENS[rest / 10]); rest %= 10; }
        if (rest && !(i == 1 && part == 1 && out.empty())) join(out, (i ? SCALES[i].she : she) && rest < 3 ? rest == 1 ? U"одна" : U"две" : UNITS[rest]);
        if (i) join(out, SCALES[i].forms[form(part)]);
    }
    return out;
}

U spelled(const U &digits) {
    U out;
    for (char32_t c : digits) join(out, UNITS[c - '0']);
    return out;
}

// A whole number as written, 007 and very long ones digit by digit
U whole(const U &digits, bool she) {
    if (digits.size() > 12 || (digits.size() > 1 && digits[0] == '0')) return spelled(digits);
    return cardinal(std::stoull(narrow(digits)), she);
}

const Word *money(char32_t c) {
    static const std::map<char32_t, Word> all = {{U'€', {{U"евро", U"евро", U"евро"}}}, {U'$', {{U"доллар", U"доллара", U"долларов"}}},
        {U'£', {{U"фунт", U"фунта", U"фунтов"}}}, {U'₽', {{U"рубль", U"рубля", U"рублей"}}}, {U'₴', {{U"гривна", U"гривны", U"гривен"}, true}}, {U'₺', {{U"лира", U"лиры", U"лир"}, true}}};
    auto it = all.find(c);
    return it == all.end() ? nullptr : &it->second;
}
const Word PERCENT{{U"процент", U"процента", U"процентов"}}, DEGREE{{U"градус", U"градуса", U"градусов"}};

// Reads the number at s[i] with everything that belongs to it, moves i behind it
U number(const U &s, size_t &i, const Word *unit) {
    auto run = [&](size_t from) { size_t n = 0; while (from + n < s.size() && digit(s[from + n])) n++; return n; };
    auto at = [&](size_t k) { return k < s.size() ? s[k] : U'\0'; };
    size_t n = run(i);
    U digits = s.substr(i, n), tail;
    i += n;

    // 15:30
    if (n <= 2 && at(i) == ':' && run(i + 1) == 2 && at(i + 3) != ':' && std::stoi(narrow(digits)) < 24 && at(i + 1) < '6') {
        U minutes = s.substr(i + 1, 2), out = cardinal(std::stoull(narrow(digits)), false);
        i += 3;
        join(out, minutes[0] == '0' ? spelled(minutes) : whole(minutes, false));
        return out;
    }
    // 03.01.2027
    size_t m = at(i) == '.' ? run(i + 1) : 0;
    if (n <= 2 && m && m <= 2 && at(i + 1 + m) == '.' && run(i + 2 + m) == 4) {
        int d = std::stoi(narrow(digits)), month = std::stoi(narrow(s.substr(i + 1, m)));
        if (d >= 1 && d <= 31 && month >= 1 && month <= 12) {
            U out = day(d) + U" " + MONTHS[month - 1] + U" " + whole(s.substr(i + 2 + m, 4), false);
            i += m + 6;
            return out;
        }
    }
    // 40 000, 1.500, 1,500,000. One group after a comma is a decimal: 1,500
    if (n <= 3 && digits[0] != '0') {
        char32_t mark = at(i);
        size_t end = i, groups = 0;
        while ((mark == ' ' || mark == '.' || mark == ',' || mark == '\'') && at(end) == mark && run(end + 1) == 3) { end += 4; groups++; }
        if (groups && (mark != ',' || groups > 1)) {
            for (size_t k = i; k < end; k += 4) digits += s.substr(k + 1, 3);
            i = end;
        }
    }
    // 3,5 but not 3.01.2027
    if ((at(i) == ',' || at(i) == '.') && run(i + 1)) {
        size_t m = run(i + 1), next = i + 1 + m;
        if (!((at(next) == '.' || at(next) == ',') && run(next + 1))) { tail = s.substr(i + 1, m); i = next; }
    }

    size_t k = i;
    while (at(k) == ' ') k++;
    const Word *scale = nullptr;
    static const std::pair<U, int> SHORT[] = {{U"тыс", 1}, {U"млн", 2}, {U"млрд", 3}};
    for (auto &[name, power] : SHORT) if (starts(s, k, name) && !russian(lower(at(k + name.size())))) {
        scale = &SCALES[power];
        i = k + name.size();
        if (at(i) == '.' && at(i + 1) == ' ') i++;
        k = i;
        while (at(k) == ' ') k++;
    }
    bool million = starts(s, k, U"миллион") || starts(s, k, U"миллиард") || starts(s, k, U"тысяч");
    if (!unit) {
        if (at(k) == '%') { unit = &PERCENT; i = k + 1; }
        else if (at(k) == U'°') { unit = &DEGREE; i = k + 1; if (at(i) == 'C' || at(i) == U'С') i++; }
        else if (const Word *m = money(at(k))) { unit = m; i = k + 1; }
    } else if (million) {  // $5 миллионов: the money goes after the word
        while (k < s.size() && russian(lower(s[k]))) k++;
    }

    U out;
    if (!tail.empty()) {
        static const Word PARTS[] = {{{U"десятая", U"десятых", U"десятых"}}, {{U"сотая", U"сотых", U"сотых"}}, {{U"тысячная", U"тысячных", U"тысячных"}}};
        out = whole(digits, true);
        join(out, digits.back() == '1' && (digits.size() < 2 || digits[digits.size() - 2] != '1') ? U"целая" : U"целых");
        if (tail.size() <= 3) {
            uint64_t part = std::stoull(narrow(tail));
            join(out, cardinal(part, true));
            join(out, PARTS[tail.size() - 1].forms[form(part)]);
        } else join(out, spelled(tail));
        if (scale) join(out, scale->forms[1]);
        if (unit) join(out, scale ? unit->forms[2] : unit->forms[1]);
        return out;
    }
    uint64_t value = digits.size() > 12 ? 5 : std::stoull(narrow(digits));
    if (!unit && !scale && value >= 1 && value <= 31 && digits.size() <= 2) {  // 3 марта
        for (const U &month : MONTHS)
            if (starts(s, k, month) && !russian(lower(at(k + month.size()))))
                return day(value);
    }
    bool she = scale ? scale->she : unit ? unit->she : false;
    if (!scale && !unit) for (const U &w : {U"тысяч", U"минут", U"секунд", U"недел", U"таб", U"штук", U"копе", U"комнат", U"стран", U"книг", U"машин", U"бутыл", U"ноч", U"остановк", U"женщин", U"лир", U"гривн"})
        if (starts(s, k, w)) she = true;
    out = whole(digits, she);
    if (scale) join(out, scale->forms[form(value)]);
    if (unit && million && !scale) {
        join(out, s.substr(i, k - i).substr(s.substr(i, k - i).find_first_not_of(U' ')));
        i = k;
        join(out, unit->forms[2]);
    } else if (unit) join(out, unit->forms[scale ? 2 : form(value)]);
    return out;
}

// ---- Other alphabets in Russian letters, roughly

void foreign(const U &s, size_t &i, U &out) {
    static const std::pair<U, U> TWO[] = {{U"sch", U"ш"}, {U"sh", U"ш"}, {U"ch", U"ч"}, {U"th", U"т"}, {U"ph", U"ф"}, {U"ck", U"к"}, {U"ee", U"и"}, {U"oo", U"у"}, {U"qu", U"кв"},
                                          {U"ου", U"у"}, {U"μπ", U"б"}, {U"ντ", U"д"}, {U"ει", U"и"}, {U"οι", U"и"}, {U"αι", U"е"}};
    for (auto &[a, b] : TWO) if (starts(s, i, a)) { out += b; i += a.size(); return; }
    char32_t c = lower(s[i++]);
    if (c == 'x') out += U"кс";
    else if (c == U'χ') out += U"х";
    else if (c == U'ξ') out += U"кс";
    else if (c == U'ψ') out += U"пс";
    else if (c == 'j') out += U"дж";
    else {
        static const auto table = [] {
            std::unordered_map<char32_t, char32_t> t;
            const U a = U"abcdefghiklmnopqrstuvwyzαβγδεζηθικλμνοπρσςτυφωßøłđæœı", b = U"абкдефгхиклмнопкрстуввизавгдезитиклмнопрсстифосолдэеи";
            for (size_t k = 0; k < a.size() && k < b.size(); k++) t.emplace(a[k], b[k]);
            return t;
        }();
        auto it = table.find(c);
        if (it != table.end()) out += it->second;
    }
}

const U SILERO = U"|!'+,-.:;?hабвгдежзийклмнопрстуфхцчшщъыьэюяёєіїјўґғҕҗҙқҝҡңҥҫүұҳҷҹһӑӗәӝӟӣӥӧөӯӱӳӵӏ—… ";

// Everything Silero would silently drop or misread becomes Russian words
U readable(const U &text) {
    U s, out;
    for (char32_t c : text) {
        const U *d = c < 0x400 || c >= 0x2000 ? c == U'…' ? nullptr : decomposed(c) : nullptr;
        for (char32_t x : d ? *d : U(1, c)) if (!combining(x)) s += x == 0x2212 ? U'-' : x == 0x2013 ? U'—' : x == 0x2019 ? U'\'' : space(x) ? U' ' : x;
    }
    auto words = [&](const U &w) {
        if (!out.empty() && out.back() != ' ' && out.back() != '-') out += U' ';
        out += w;
    };
    for (size_t i = 0; i < s.size();) {
        char32_t c = s[i], next = i + 1 < s.size() ? s[i + 1] : 0;
        bool fresh = !i || space(s[i - 1]) || s[i - 1] == '(';
        const Word *unit = money(c);
        size_t sum = i + 1;
        while (unit && sum < s.size() && s[sum] == ' ') sum++;
        if (digit(c) || (unit && sum < s.size() && digit(s[sum]))) {
            if (unit) i = sum;
            words(number(s, i, unit));
            char32_t after = i < s.size() ? s[i] : 0;
            if (after && (russian(lower(after)) || (lower(after) >= 'a' && lower(after) <= 'z') || digit(after))) out += U' ';
        } else if ((c == '-' || c == '+') && digit(next) && (fresh || c == '+')) { words(c == '-' ? U"минус " : U"плюс "); i++; }
        else if (unit) { words(unit->forms[2]); i++; }
        else if (c == '+') { words(U"плюс "); i++; }  // for Silero + is a stress mark
        else if (c == '%') { words(U"процентов"); i++; }
        else if (c == '&') { words(U"и"); i++; }
        else if (c == '@') { words(U"собака "); i++; }
        else if (c == '=') { words(U"равно"); i++; }
        else if (c == U'°') { words(U"градусов"); i++; }
        else if (c == U'№' || (c == '#' && digit(next))) { words(U"номер "); i++; }
        else if (c == '/' || c == '_' || c == '|') { out += U' '; i++; }
        else if (c < 0x80 ? lower(c) >= 'a' && lower(c) <= 'z' : c < 0x400) foreign(s, i, out);
        else { out += c; i++; }
    }
    return out;
}

// Words with a stress, sorted by bytes: "word<TAB>letters before the stressed one"
struct Stress {
    string all;
    explicit Stress(const string &path) : all(slurp(path)) {}
    int find(const string &word) const {
        size_t a = 0, b = all.size();
        while (a < b) {
            size_t line = (a + b) / 2;
            while (line > a && all[line - 1] != '\n') line--;
            size_t tab = all.find('\t', line), end = all.find('\n', line);
            if (tab == string::npos || end == string::npos) return -1;
            int order = word.compare(0, string::npos, all, line, tab - line);
            if (!order) return atoi(all.c_str() + tab + 1);
            if (order < 0) b = line; else a = end + 1;
        }
        return -1;
    }
};

U stressed(const U &s, const Stress &known) {
    U out;
    for (size_t i = 0; i < s.size();) {
        size_t n = i;
        U word;
        while (n < s.size() && russian(lower(s[n]))) word += lower(s[n++]);
        if (word.empty()) { out += lower(s[i++]); continue; }
        int at = known.find(narrow(word));
        if (at >= 0 && size_t(at) <= word.size()) word.insert(size_t(at), 1, U'+');
        out += word;
        i = n;
    }
    return out;
}

// Parts of at most 200 letters, cut after a sentence, else after a clause, else between words
std::vector<U> parts(U s) {
    std::vector<U> out;
    const size_t MOST = 200, LEAST = 40;
    while (s.size() > MOST) {
        size_t cut = 0;
        for (const U &marks : {U".!?…;", U",:—", U""}) {
            for (size_t i = MOST; i-- > LEAST && !cut;)
                if (space(s[i]) && (marks.empty() || marks.find(s[i - 1]) != U::npos)) cut = i;
            if (cut) break;
        }
        if (!cut) cut = MOST;
        out.push_back(s.substr(0, cut));
        s.erase(0, cut);
    }
    out.push_back(s);
    for (U &p : out) {
        while (!p.empty() && space(p.back())) p.pop_back();
        size_t a = 0;
        while (a < p.size() && space(p[a])) a++;
        p.erase(0, a);
    }
    return out;
}

bool audible(const U &s) {
    for (char32_t c : s) if (digit(c) || (lower(c) >= 'a' && lower(c) <= 'z') || (c >= 0xC0 && c < 0x2000 && !combining(c))) return true;
    return false;
}

}  // namespace

string voice_numbers(const string &kind, const string &lang, const string &text, const string &models) {
    string out;
    auto add = [&](const std::vector<int> &ids) {
        if (!out.empty()) out += '|';
        for (size_t i = 0; i < ids.size(); i++) out += (i ? " " : "") + std::to_string(ids[i]);
    };
    if (kind == "silero" && lang.substr(0, 2) == "ru") {
        static const Stress known(models + "/silero/stress.txt");
        for (const U &part : parts(readable(wide(text)))) {
            if (!audible(part)) continue;
            std::vector<int> ids{2};
            for (char32_t c : stressed(part, known)) if (size_t at = SILERO.find(c); at != U::npos) ids.push_back(int(at) + 2);
            ids.push_back(1);
            add(ids);
        }
        return out;
    }
    if (kind == "supertonic") {
        static const string raw = slurp(models + "/supertonic/unicode_indexer.bin");
        auto *table = reinterpret_cast<const int32_t *>(raw.data());
        for (const U &part : parts(wide(text))) {
            if (!audible(part)) continue;
            U s = wide("<" + lang.substr(0, 2) + ">");
            for (char32_t c : part) if (const U *d = decomposed(c)) s += *d; else s += c;
            s += wide("</" + lang.substr(0, 2) + ">");
            std::vector<int> ids;
            for (char32_t c : s) if (c < raw.size() / 4 && table[c] >= 0) ids.push_back(table[c]);
            add(ids);
        }
        return out;
    }
    throw std::runtime_error("no text preparation for " + kind + " " + lang);
}
