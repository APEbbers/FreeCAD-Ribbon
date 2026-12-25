# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'TabGroupsSRZtms.ui'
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
from PySide6.QtWidgets import (QApplication, QComboBox, QFrame, QGridLayout,
    QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QPushButton, QSizePolicy, QSpacerItem, QToolButton,
    QWidget)

class Ui_Form(object):
    def setupUi(self, Form):
        if not Form.objectName():
            Form.setObjectName(u"Form")
        Form.resize(588, 453)
        self.gridLayout_4 = QGridLayout(Form)
        self.gridLayout_4.setObjectName(u"gridLayout_4")
        self.gridLayout_2 = QGridLayout()
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.AddWorkbench = QToolButton(Form)
        self.AddWorkbench.setObjectName(u"AddWorkbench")
        self.AddWorkbench.setArrowType(Qt.ArrowType.RightArrow)

        self.gridLayout_2.addWidget(self.AddWorkbench, 1, 0, 1, 1)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_2.addItem(self.verticalSpacer, 4, 0, 1, 1)

        self.RemoveWorkbench = QToolButton(Form)
        self.RemoveWorkbench.setObjectName(u"RemoveWorkbench")
        self.RemoveWorkbench.setArrowType(Qt.ArrowType.LeftArrow)

        self.gridLayout_2.addWidget(self.RemoveWorkbench, 3, 0, 1, 1)

        self.verticalSpacer_2 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_2.addItem(self.verticalSpacer_2, 0, 0, 1, 1)


        self.gridLayout_4.addLayout(self.gridLayout_2, 1, 1, 1, 1)

        self.gridLayout = QGridLayout()
        self.gridLayout.setObjectName(u"gridLayout")
        self.GroupSelector = QComboBox(Form)
        self.GroupSelector.setObjectName(u"GroupSelector")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.GroupSelector.sizePolicy().hasHeightForWidth())
        self.GroupSelector.setSizePolicy(sizePolicy)
        self.GroupSelector.setEditable(False)

        self.gridLayout.addWidget(self.GroupSelector, 1, 0, 1, 1)

        self.DeleteGroup = QPushButton(Form)
        self.DeleteGroup.setObjectName(u"DeleteGroup")

        self.gridLayout.addWidget(self.DeleteGroup, 1, 1, 1, 1)

        self.WorkbenchList = QListWidget(Form)
        self.WorkbenchList.setObjectName(u"WorkbenchList")

        self.gridLayout.addWidget(self.WorkbenchList, 3, 0, 1, 2)

        self.GroupName = QLineEdit(Form)
        self.GroupName.setObjectName(u"GroupName")

        self.gridLayout.addWidget(self.GroupName, 2, 0, 1, 2)

        self.CreateGroup = QPushButton(Form)
        self.CreateGroup.setObjectName(u"CreateGroup")

        self.gridLayout.addWidget(self.CreateGroup, 4, 0, 1, 2)


        self.gridLayout_4.addLayout(self.gridLayout, 1, 2, 1, 1)

        self.AvailableWorkbenches = QListWidget(Form)
        self.AvailableWorkbenches.setObjectName(u"AvailableWorkbenches")

        self.gridLayout_4.addWidget(self.AvailableWorkbenches, 1, 0, 1, 1)

        self.label = QLabel(Form)
        self.label.setObjectName(u"label")

        self.gridLayout_4.addWidget(self.label, 0, 0, 1, 3)

        self.frame = QFrame(Form)
        self.frame.setObjectName(u"frame")
        self.gridLayout_3 = QGridLayout(self.frame)
        self.gridLayout_3.setObjectName(u"gridLayout_3")
        self.Cancel = QPushButton(self.frame)
        self.Cancel.setObjectName(u"Cancel")

        self.gridLayout_3.addWidget(self.Cancel, 0, 1, 1, 1)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_3.addItem(self.horizontalSpacer, 0, 0, 1, 1)

        self.Ok = QPushButton(self.frame)
        self.Ok.setObjectName(u"Ok")

        self.gridLayout_3.addWidget(self.Ok, 0, 3, 1, 1)

        self.Apply = QPushButton(self.frame)
        self.Apply.setObjectName(u"Apply")

        self.gridLayout_3.addWidget(self.Apply, 0, 2, 1, 1)


        self.gridLayout_4.addWidget(self.frame, 2, 0, 1, 3)


        self.retranslateUi(Form)

        QMetaObject.connectSlotsByName(Form)
    # setupUi

    def retranslateUi(self, Form):
        Form.setWindowTitle(QCoreApplication.translate("Form", u"Form", None))
        self.AddWorkbench.setText(QCoreApplication.translate("Form", u"...", None))
        self.RemoveWorkbench.setText(QCoreApplication.translate("Form", u"...", None))
        self.GroupSelector.setPlaceholderText("")
        self.DeleteGroup.setText("")
        self.GroupName.setPlaceholderText(QCoreApplication.translate("Form", u"Enter a name for the new group...", None))
        self.CreateGroup.setText(QCoreApplication.translate("Form", u"Create/update tab group", None))
        self.label.setText(QCoreApplication.translate("Form", u"Select workbenches and add them to a tab group", None))
        self.Cancel.setText(QCoreApplication.translate("Form", u"Cancel", None))
#if QT_CONFIG(shortcut)
        self.Cancel.setShortcut(QCoreApplication.translate("Form", u"Esc", None))
#endif // QT_CONFIG(shortcut)
        self.Ok.setText(QCoreApplication.translate("Form", u"Ok", None))
        self.Apply.setText(QCoreApplication.translate("Form", u"Apply", None))
    # retranslateUi

