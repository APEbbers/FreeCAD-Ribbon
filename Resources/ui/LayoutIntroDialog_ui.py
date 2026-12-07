# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'LayoutIntroDialoghylLRn.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QDialog, QGridLayout, QLabel,
    QPushButton, QRadioButton, QSizePolicy, QSpacerItem,
    QWidget)

class Ui_Dialog(object):
    def setupUi(self, Dialog):
        if not Dialog.objectName():
            Dialog.setObjectName(u"Dialog")
        Dialog.resize(551, 358)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(Dialog.sizePolicy().hasHeightForWidth())
        Dialog.setSizePolicy(sizePolicy)
        self.gridLayout = QGridLayout(Dialog)
        self.gridLayout.setObjectName(u"gridLayout")
        self.verticalSpacer = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout.addItem(self.verticalSpacer, 1, 1, 1, 1)

        self.verticalSpacer_2 = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout.addItem(self.verticalSpacer_2, 8, 1, 1, 1)

        self.OkButton = QPushButton(Dialog)
        self.OkButton.setObjectName(u"OkButton")

        self.gridLayout.addWidget(self.OkButton, 9, 1, 1, 1)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout.addItem(self.horizontalSpacer, 9, 0, 1, 1)

        self.horizontalSpacer_2 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout.addItem(self.horizontalSpacer_2, 9, 2, 1, 1)

        self.Message = QLabel(Dialog)
        self.Message.setObjectName(u"Message")
        sizePolicy.setHeightForWidth(self.Message.sizePolicy().hasHeightForWidth())
        self.Message.setSizePolicy(sizePolicy)
        self.Message.setMinimumSize(QSize(0, 0))
        self.Message.setMaximumSize(QSize(16777215, 70))
        self.Message.setSizeIncrement(QSize(0, 0))
        self.Message.setWordWrap(True)

        self.gridLayout.addWidget(self.Message, 0, 0, 1, 3)

        self.Layout_1 = QRadioButton(Dialog)
        self.Layout_1.setObjectName(u"Layout_1")

        self.gridLayout.addWidget(self.Layout_1, 2, 0, 1, 3)

        self.Layout_2 = QRadioButton(Dialog)
        self.Layout_2.setObjectName(u"Layout_2")

        self.gridLayout.addWidget(self.Layout_2, 3, 0, 1, 3)

        self.Layout_3 = QRadioButton(Dialog)
        self.Layout_3.setObjectName(u"Layout_3")

        self.gridLayout.addWidget(self.Layout_3, 4, 0, 1, 3)

        self.Layout_4 = QRadioButton(Dialog)
        self.Layout_4.setObjectName(u"Layout_4")

        self.gridLayout.addWidget(self.Layout_4, 5, 0, 1, 3)

        self.label = QLabel(Dialog)
        self.label.setObjectName(u"label")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.label.sizePolicy().hasHeightForWidth())
        self.label.setSizePolicy(sizePolicy1)
        self.label.setMinimumSize(QSize(0, 20))

        self.gridLayout.addWidget(self.label, 6, 0, 1, 3)

        self.CurrentLayout = QRadioButton(Dialog)
        self.CurrentLayout.setObjectName(u"CurrentLayout")

        self.gridLayout.addWidget(self.CurrentLayout, 7, 0, 1, 3)


        self.retranslateUi(Dialog)

        QMetaObject.connectSlotsByName(Dialog)
    # setupUi

    def retranslateUi(self, Dialog):
        Dialog.setWindowTitle(QCoreApplication.translate("Dialog", u"Dialog", None))
        self.OkButton.setText(QCoreApplication.translate("Dialog", u"Ok", None))
        self.Message.setText(QCoreApplication.translate("Dialog", u"With this update, new predefined layouts are introduced. \n"
"Select one of the 4 layouts below or keep your current layout. \n"
"Your current layout will also be saved  as a user layout named \"User layout #1\".", None))
        self.Layout_1.setText(QCoreApplication.translate("Dialog", u"Default", None))
        self.Layout_2.setText(QCoreApplication.translate("Dialog", u"Large and medium buttons", None))
        self.Layout_3.setText(QCoreApplication.translate("Dialog", u"Only small buttons", None))
        self.Layout_4.setText(QCoreApplication.translate("Dialog", u"Only medium buttons", None))
        self.label.setText(QCoreApplication.translate("Dialog", u"Or", None))
        self.CurrentLayout.setText(QCoreApplication.translate("Dialog", u"Keep current layout", None))
    # retranslateUi

