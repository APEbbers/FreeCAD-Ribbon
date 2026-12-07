# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'LayoutIntroDialogGOrLbn.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide.QtWidgets import (QAbstractButton, QApplication, QDialog, QDialogButtonBox,
    QGridLayout, QLabel, QRadioButton, QSizePolicy,
    QWidget)

class Ui_Dialog(object):
    def setupUi(self, Dialog):
        if not Dialog.objectName():
            Dialog.setObjectName(u"Dialog")
        Dialog.resize(340, 315)
        self.gridLayout = QGridLayout(Dialog)
        self.gridLayout.setObjectName(u"gridLayout")
        self.Layout_1 = QRadioButton(Dialog)
        self.Layout_1.setObjectName(u"Layout_1")

        self.gridLayout.addWidget(self.Layout_1, 1, 0, 1, 1)

        self.buttonBox = QDialogButtonBox(Dialog)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setOrientation(Qt.Orientation.Horizontal)
        self.buttonBox.setStandardButtons(QDialogButtonBox.StandardButton.Cancel|QDialogButtonBox.StandardButton.Ok)
        self.buttonBox.setCenterButtons(True)

        self.gridLayout.addWidget(self.buttonBox, 5, 0, 1, 1)

        self.Layout_3 = QRadioButton(Dialog)
        self.Layout_3.setObjectName(u"Layout_3")

        self.gridLayout.addWidget(self.Layout_3, 3, 0, 1, 1)

        self.Message = QLabel(Dialog)
        self.Message.setObjectName(u"Message")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.Message.sizePolicy().hasHeightForWidth())
        self.Message.setSizePolicy(sizePolicy)
        self.Message.setWordWrap(True)

        self.gridLayout.addWidget(self.Message, 0, 0, 1, 1)

        self.Layout_4 = QRadioButton(Dialog)
        self.Layout_4.setObjectName(u"Layout_4")

        self.gridLayout.addWidget(self.Layout_4, 4, 0, 1, 1)

        self.Layout_2 = QRadioButton(Dialog)
        self.Layout_2.setObjectName(u"Layout_2")

        self.gridLayout.addWidget(self.Layout_2, 2, 0, 1, 1)


        self.retranslateUi(Dialog)
        self.buttonBox.accepted.connect(Dialog.accept)
        self.buttonBox.rejected.connect(Dialog.reject)

        QMetaObject.connectSlotsByName(Dialog)
    # setupUi

    def retranslateUi(self, Dialog):
        Dialog.setWindowTitle(QCoreApplication.translate("Dialog", u"Dialog", None))
        self.Layout_1.setText(QCoreApplication.translate("Dialog", u"Default", None))
        self.Layout_3.setText(QCoreApplication.translate("Dialog", u"Only small buttons", None))
        self.Message.setText(QCoreApplication.translate("Dialog", u"With this update, predefined layouts are introduced. Select one of the 4 layouts below. Your current layout will be saved  and is present as user layout named \"User layout #1\".\n"
"\n"
"Click \"Cancel\" to keep your current layout.", None))
        self.Layout_4.setText(QCoreApplication.translate("Dialog", u"Only medium buttons", None))
        self.Layout_2.setText(QCoreApplication.translate("Dialog", u"Large and medium buttons", None))
    # retranslateUi

