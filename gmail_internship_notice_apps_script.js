// WARNING:
// Do not run this on a work/school Google Workspace Gmail account unless the
// organization/admin explicitly approves it. Apps Script requires Gmail/Sheets
// permissions and may be visible in admin policy/audit contexts.
// Use this only on a personal Gmail account or an approved workspace account.

const CONFIG = {
  spreadsheetId: 'PASTE_SPREADSHEET_ID_HERE',
  sheetName: 'notices',
  processedLabel: 'career/processed',
  matchedLabel: 'career/matched',
  highFitLabel: 'career/high-fit',
  searchQuery: 'newer_than:3d -label:career/processed',
  maxThreads: 80,
  highFitThreshold: 10,
  notifyEmail: '',
};

const POSITIVE_RULES = [
  { name: 'core_notice', score: 3, keywords: ['인턴', 'internship', '현장실습', '실습생', '체험형', '추천채용'] },
  { name: 'it_dev', score: 3, keywords: ['IT', '개발', 'SW', '소프트웨어', '백엔드', '프론트엔드', 'API', '시스템', '플랫폼'] },
  { name: 'data', score: 3, keywords: ['데이터', 'SQL', 'Python', 'BI', '대시보드', '리포트', '분석', 'Tableau', '로그'] },
  { name: 'planning_pm', score: 2, keywords: ['서비스기획', '프로덕트', 'PM', 'PO', '요구사항', '화면정의', 'Figma', '제안서'] },
  { name: 'qa', score: 2, keywords: ['QA', '테스트', 'Test Case', '검증', '품질', 'BTS', '버그', '자동화'] },
  { name: 'ai_automation', score: 2, keywords: ['AI', 'LLM', '자동화', 'Claude', 'Cursor', '프롬프트', 'RPA', '업무개선'] },
  { name: 'domain_fit', score: 1, keywords: ['금융', '핀테크', '통신', '반도체', '제조', 'SaaS', '커머스', '게임', '모빌리티', '헬스케어'] },
];

const NEGATIVE_RULES = [
  { name: 'grade_limit', score: -4, keywords: ['4학년', '졸업예정자', '기졸업자', '2027년 2월 졸업'] },
  { name: 'conversion_burden', score: -2, keywords: ['채용연계형', '전환형', '정규직 전환', '6개월', '장기현장실습'] },
  { name: 'far_from_it', score: -2, keywords: ['단순 홍보', '콘텐츠 제작', '카드뉴스', 'SNS 운영', '총무', '사무보조'] },
  { name: 'overqualified', score: -3, keywords: ['석사', '경력', '3년 이상', '고급', 'expert'] },
];

function setupCareerNoticeAutomation() {
  ensureLabel_(CONFIG.processedLabel);
  ensureLabel_(CONFIG.matchedLabel);
  ensureLabel_(CONFIG.highFitLabel);
  ensureSheet_();

  ScriptApp.newTrigger('scanCareerEmails')
    .timeBased()
    .everyDays(1)
    .atHour(8)
    .create();
}

function scanCareerEmails() {
  const processedLabel = ensureLabel_(CONFIG.processedLabel);
  const matchedLabel = ensureLabel_(CONFIG.matchedLabel);
  const highFitLabel = ensureLabel_(CONFIG.highFitLabel);
  const sheet = ensureSheet_();
  const knownIds = getKnownMessageIds_(sheet);
  const threads = GmailApp.search(CONFIG.searchQuery, 0, CONFIG.maxThreads);
  const highFitRows = [];

  threads.forEach(thread => {
    const messages = thread.getMessages();
    let threadMatched = false;
    let threadHighFit = false;

    messages.forEach(message => {
      const messageId = message.getId();
      if (knownIds.has(messageId)) return;

      const subject = message.getSubject() || '';
      const body = message.getPlainBody() || '';
      const text = `${subject}\n${body}`;
      const result = scoreNotice_(text);

      if (result.positiveSignals.length === 0) return;

      const grade = gradeFromScore_(result.score);
      const gmailUrl = `https://mail.google.com/mail/u/0/#inbox/${messageId}`;
      const summary = makeSummary_(body);
      const row = [
        new Date(),
        message.getDate(),
        message.getFrom(),
        subject,
        result.score,
        grade,
        result.positiveSignals.join(', '),
        result.negativeSignals.join(', '),
        summary,
        gmailUrl,
        messageId,
      ];

      sheet.appendRow(row);
      knownIds.add(messageId);
      threadMatched = true;

      if (result.score >= CONFIG.highFitThreshold) {
        threadHighFit = true;
        highFitRows.push(row);
      }
    });

    if (threadMatched) thread.addLabel(matchedLabel);
    if (threadHighFit) thread.addLabel(highFitLabel);
    thread.addLabel(processedLabel);
  });

  if (CONFIG.notifyEmail && highFitRows.length > 0) {
    sendHighFitDigest_(highFitRows);
  }
}

function scoreNotice_(text) {
  const normalized = text.toLowerCase();
  let score = 0;
  const positiveSignals = [];
  const negativeSignals = [];

  POSITIVE_RULES.forEach(rule => {
    const matched = rule.keywords.filter(keyword => normalized.includes(keyword.toLowerCase()));
    if (matched.length > 0) {
      score += rule.score;
      positiveSignals.push(`${rule.name}:${matched.join('/')}`);
    }
  });

  NEGATIVE_RULES.forEach(rule => {
    const matched = rule.keywords.filter(keyword => normalized.includes(keyword.toLowerCase()));
    if (matched.length > 0) {
      score += rule.score;
      negativeSignals.push(`${rule.name}:${matched.join('/')}`);
    }
  });

  return { score, positiveSignals, negativeSignals };
}

function gradeFromScore_(score) {
  if (score >= 10) return 'A';
  if (score >= 6) return 'B';
  if (score >= 3) return 'C';
  return 'D';
}

function makeSummary_(body) {
  return body
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, 300);
}

function ensureLabel_(name) {
  return GmailApp.getUserLabelByName(name) || GmailApp.createLabel(name);
}

function ensureSheet_() {
  const ss = SpreadsheetApp.openById(CONFIG.spreadsheetId);
  let sheet = ss.getSheetByName(CONFIG.sheetName);

  if (!sheet) {
    sheet = ss.insertSheet(CONFIG.sheetName);
    sheet.appendRow([
      'scannedAt',
      'receivedAt',
      'from',
      'subject',
      'score',
      'grade',
      'positiveSignals',
      'negativeSignals',
      'summary',
      'gmailUrl',
      'messageId',
    ]);
  }

  return sheet;
}

function getKnownMessageIds_(sheet) {
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return new Set();

  const values = sheet.getRange(2, 11, lastRow - 1, 1).getValues();
  return new Set(values.flat().filter(Boolean));
}

function sendHighFitDigest_(rows) {
  const lines = rows.map(row => {
    const subject = row[3];
    const score = row[4];
    const grade = row[5];
    const positives = row[6];
    const negatives = row[7];
    const url = row[9];
    return `- [${grade}/${score}] ${subject}\n  + ${positives}\n  - ${negatives || '감점 없음'}\n  ${url}`;
  });

  GmailApp.sendEmail(
    CONFIG.notifyEmail,
    `[인턴공고 자동체크] A등급 공고 ${rows.length}개`,
    lines.join('\n\n')
  );
}
