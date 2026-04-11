def build_stylesheet() -> str:
    return """
QMainWindow {
    background: #eef3fa;
    color: #22324a;
}

QWidget {
    color: #22324a;
    font-family: "Microsoft YaHei UI", "PingFang SC", "Segoe UI";
    font-size: 13px;
}

#appShell {
    background: #eef3fa;
}

#mainSurface {
    background: #f7f9fc;
}

#windowTopBar {
    background: #ffffff;
    border: 1px solid #dfe8f3;
    border-radius: 12px;
}

#windowTitleLabel {
    font-size: 24px;
    font-weight: 700;
    color: #1b2b46;
}

#windowBreadcrumb {
    color: #7a8aa0;
    font-size: 12px;
}

#sidebarShell {
    background: #eef3fa;
    border-right: 1px solid #dbe5f0;
    min-width: 168px;
    max-width: 168px;
}

#brandTitle {
    color: #2557d6;
    font-size: 26px;
    font-weight: 700;
}

#brandVersion,
#mutedText {
    color: #8a98ad;
    font-size: 12px;
}

#navButton {
    background: transparent;
    color: #50627b;
    border-radius: 10px;
    border: none;
    text-align: left;
    padding: 14px 14px;
    font-weight: 600;
}

#navButton:checked {
    background: #ffffff;
    color: #2557d6;
    border-left: 4px solid #2557d6;
    padding-left: 10px;
    text-align: left;
}

#navButton:hover {
    background: #f8fbff;
    color: #2557d6;
    text-align: left;
}

#pageSurface {
    background: transparent;
}

#pageHeader {
    background: transparent;
}

#pageTitle {
    font-size: 28px;
    font-weight: 700;
    color: #1c2c45;
}

#pageSubtitle {
    color: #7a8aa0;
    font-size: 13px;
}

#pageHeaderButton,
#primaryButton {
    background: #0d5ea8;
    color: #ffffff;
    border: 1px solid #0a5798;
    border-radius: 8px;
    padding: 11px 18px;
    font-weight: 700;
    min-height: 22px;
}

#secondaryButton {
    background: #f4f7fb;
    color: #3c4e67;
    border: 1px solid #d8e1ec;
    border-radius: 8px;
    padding: 10px 16px;
    font-weight: 600;
}

#dangerButton {
    background: #ffffff;
    color: #b64d48;
    border: 1px solid #f0c8c5;
    border-radius: 8px;
    padding: 10px 16px;
    font-weight: 600;
}

QPushButton {
    background: #0d5ea8;
    color: #ffffff;
    border: 1px solid #0a5798;
    border-radius: 8px;
    padding: 8px 14px;
}

QPushButton:disabled {
    background: #d6dfeb;
    color: #f7f9fc;
    border-color: #d6dfeb;
}

#pageCard,
#optionPanel,
#taskSummaryPanel,
#statusCard {
    background: #ffffff;
    border: 1px solid #e1e9f3;
    border-radius: 14px;
}

#dropZone {
    background: #fbfdff;
    border: 2px dashed #c9d6e5;
    border-radius: 14px;
}

#dropZoneIcon {
    font-size: 34px;
    color: #3e8bdb;
}

#dropZoneTitle {
    font-size: 18px;
    font-weight: 700;
    color: #2c3e59;
}

#statusCardTitle,
#fieldLabel,
#sectionEyebrow {
    color: #7b8ba1;
    font-size: 12px;
    font-weight: 700;
}

#sectionTitle {
    font-size: 18px;
    font-weight: 700;
    color: #23344d;
}

#statusCardValue,
#summaryTaskName {
    font-size: 26px;
    font-weight: 700;
    color: #1d2d46;
}

#summaryProgress {
    font-size: 16px;
    font-weight: 700;
    color: #0d5ea8;
}

#summaryStatus,
#statusCardDetail,
#envValue,
#helpBody {
    color: #54657e;
    font-size: 13px;
}

#statusCardBadge {
    border-radius: 10px;
    padding: 5px 10px;
    font-size: 11px;
    font-weight: 700;
}

#statusCardBadge[status="success"] {
    background: #e8f8ef;
    color: #1f9a63;
}

#statusCardBadge[status="failed"] {
    background: #fff0ef;
    color: #d44f4a;
}

#statusCardBadge[status="pending"] {
    background: #eff3f8;
    color: #8190a5;
}

QLineEdit,
QPlainTextEdit,
QTableWidget {
    background: #ffffff;
    border: 1px solid #dce5f0;
    border-radius: 8px;
    padding: 6px 8px;
}

#historyTable {
    background: #ffffff;
    border: none;
    alternate-background-color: #f8fbff;
}

#fieldInput {
    min-height: 30px;
}

#pickerButton {
    min-width: 72px;
}

QRadioButton {
    background: #f4f7fb;
    border: 1px solid #dbe4ef;
    border-radius: 8px;
    padding: 9px 14px;
    font-weight: 700;
    color: #62758f;
}

QRadioButton::indicator {
    width: 0px;
    height: 0px;
}

QRadioButton:checked {
    background: #ffffff;
    color: #2557d6;
    border-color: #cfdcf0;
}

QCheckBox {
    color: #4e617b;
    spacing: 10px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #cad6e5;
    background: #ffffff;
}

QCheckBox::indicator:checked {
    background: #2557d6;
    border-color: #2557d6;
}

QProgressBar {
    background: #edf2f7;
    border: none;
    border-radius: 4px;
    text-align: right;
    color: #4f627c;
    min-height: 8px;
}

QProgressBar::chunk {
    background: #0d5ea8;
    border-radius: 4px;
}

#taskTable {
    background: #ffffff;
    border: none;
    alternate-background-color: #f8fbff;
}

#taskTable::item {
    padding: 10px 12px;
    border-bottom: 1px solid #eef2f6;
}

QHeaderView::section {
    background: #f7f9fc;
    color: #7b8ba1;
    border: none;
    border-bottom: 1px solid #e8eef5;
    padding: 8px;
    font-weight: 700;
}

QHeaderView::section:vertical,
QTableCornerButton::section {
    background: #ffffff;
    border: none;
}

#logCard {
    background: #141d31;
    border: 1px solid #202b43;
    border-radius: 12px;
}

#logViewer {
    background: #141d31;
    color: #d6e1f1;
    border: none;
    font-family: Consolas, "Fira Code", monospace;
}

#logSectionTitle {
    color: #f2f6fb;
    font-size: 15px;
    font-weight: 700;
}

#check_log_text {
    background: #141d31;
    color: #d6e1f1;
    border: none;
    font-family: Consolas, "Fira Code", monospace;
}

QStatusBar,
#appStatusBar {
    background: #eef3fa;
    color: #7c8ea5;
    border-top: 1px solid #dde6f0;
}

#statusBarHealth {
    color: #0d5ea8;
    font-weight: 700;
}
""".strip()
