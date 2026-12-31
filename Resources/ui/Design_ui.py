# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'DesignjKKYGh.ui'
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
from PySide6.QtWidgets import (QAbstractItemView, QAbstractScrollArea, QApplication, QCheckBox,
    QComboBox, QFrame, QGridLayout, QGroupBox,
    QHBoxLayout, QHeaderView, QLabel, QLayout,
    QLineEdit, QListView, QListWidget, QListWidgetItem,
    QPushButton, QRadioButton, QScrollArea, QSizePolicy,
    QSpacerItem, QTabWidget, QTableWidget, QTableWidgetItem,
    QToolButton, QVBoxLayout, QWidget)

class Ui_Form(object):
    def setupUi(self, Form):
        if not Form.objectName():
            Form.setObjectName(u"Form")
        Form.setWindowModality(Qt.WindowModality.WindowModal)
        Form.resize(878, 794)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.MinimumExpanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(Form.sizePolicy().hasHeightForWidth())
        Form.setSizePolicy(sizePolicy)
        Form.setMinimumSize(QSize(730, 600))
        Form.setMaximumSize(QSize(100000, 10000))
        Form.setBaseSize(QSize(730, 0))
        Form.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        Form.setAutoFillBackground(False)
        self.gridLayout_53 = QGridLayout(Form)
        self.gridLayout_53.setObjectName(u"gridLayout_53")
        self.DockedButtonFrame = QFrame(Form)
        self.DockedButtonFrame.setObjectName(u"DockedButtonFrame")
        self.gridLayout_49 = QGridLayout(self.DockedButtonFrame)
        self.gridLayout_49.setObjectName(u"gridLayout_49")
        self.horizontalSpacer_10 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_49.addItem(self.horizontalSpacer_10, 0, 0, 1, 1)

        self.Cancel_2 = QPushButton(self.DockedButtonFrame)
        self.Cancel_2.setObjectName(u"Cancel_2")

        self.gridLayout_49.addWidget(self.Cancel_2, 0, 5, 1, 1)

        self.horizontalSpacer_11 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_49.addItem(self.horizontalSpacer_11, 0, 7, 1, 1)

        self.UpdateJson_2 = QPushButton(self.DockedButtonFrame)
        self.UpdateJson_2.setObjectName(u"UpdateJson_2")

        self.gridLayout_49.addWidget(self.UpdateJson_2, 0, 1, 1, 1)

        self.verticalSpacer_22 = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_49.addItem(self.verticalSpacer_22, 1, 5, 1, 1)

        self.Close_2 = QPushButton(self.DockedButtonFrame)
        self.Close_2.setObjectName(u"Close_2")

        self.gridLayout_49.addWidget(self.Close_2, 0, 3, 1, 1)

        self.SaveCurrentLayout_2 = QPushButton(self.DockedButtonFrame)
        self.SaveCurrentLayout_2.setObjectName(u"SaveCurrentLayout_2")

        self.gridLayout_49.addWidget(self.SaveCurrentLayout_2, 0, 2, 1, 1)


        self.gridLayout_53.addWidget(self.DockedButtonFrame, 0, 0, 1, 1)

        self.gridLayout_6 = QGridLayout()
        self.gridLayout_6.setObjectName(u"gridLayout_6")
        self.horizontalSpacer_2 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_6.addItem(self.horizontalSpacer_2, 3, 4, 1, 1)

        self.UpdateJson = QPushButton(Form)
        self.UpdateJson.setObjectName(u"UpdateJson")

        self.gridLayout_6.addWidget(self.UpdateJson, 3, 5, 1, 1)

        self.scrollArea = QScrollArea(Form)
        self.scrollArea.setObjectName(u"scrollArea")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Expanding)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.scrollArea.sizePolicy().hasHeightForWidth())
        self.scrollArea.setSizePolicy(sizePolicy1)
        self.scrollArea.setMinimumSize(QSize(530, 0))
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName(u"scrollAreaWidgetContents")
        self.gridLayout_26 = QGridLayout(self.scrollAreaWidgetContents)
        self.gridLayout_26.setObjectName(u"gridLayout_26")
        self.tabWidget = QTabWidget(self.scrollAreaWidgetContents)
        self.tabWidget.setObjectName(u"tabWidget")
        sizePolicy1.setHeightForWidth(self.tabWidget.sizePolicy().hasHeightForWidth())
        self.tabWidget.setSizePolicy(sizePolicy1)
        self.tabWidget.setMinimumSize(QSize(200, 0))
        font = QFont()
        font.setStyleStrategy(QFont.NoAntialias)
        self.tabWidget.setFont(font)
        self.tabWidget.setAutoFillBackground(False)
        self.tabWidget.setStyleSheet(u"")
        self.tabWidget.setInputMethodHints(Qt.InputMethodHint.ImhMultiLine)
        self.tabWidget.setTabPosition(QTabWidget.TabPosition.North)
        self.tabWidget.setTabShape(QTabWidget.TabShape.Rounded)
        self.tabWidget.setElideMode(Qt.TextElideMode.ElideNone)
        self.tabWidget.setDocumentMode(False)
        self.InItialSetup = QWidget()
        self.InItialSetup.setObjectName(u"InItialSetup")
        self.gridLayout_32 = QGridLayout(self.InItialSetup)
        self.gridLayout_32.setObjectName(u"gridLayout_32")
        self.gridLayout_30 = QGridLayout()
        self.gridLayout_30.setObjectName(u"gridLayout_30")
        self.SetupBox = QGroupBox(self.InItialSetup)
        self.SetupBox.setObjectName(u"SetupBox")
        self.gridLayout_27 = QGridLayout(self.SetupBox)
        self.gridLayout_27.setObjectName(u"gridLayout_27")
        self.gridLayout_31 = QGridLayout()
        self.gridLayout_31.setObjectName(u"gridLayout_31")
        self.label_15 = QLabel(self.SetupBox)
        self.label_15.setObjectName(u"label_15")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.label_15.sizePolicy().hasHeightForWidth())
        self.label_15.setSizePolicy(sizePolicy2)
        self.label_15.setMinimumSize(QSize(120, 0))

        self.gridLayout_31.addWidget(self.label_15, 0, 0, 1, 1)

        self.DefaultButtonSize_IS_Workbenches = QComboBox(self.SetupBox)
        self.DefaultButtonSize_IS_Workbenches.addItem("")
        self.DefaultButtonSize_IS_Workbenches.addItem("")
        self.DefaultButtonSize_IS_Workbenches.addItem("")
        self.DefaultButtonSize_IS_Workbenches.setObjectName(u"DefaultButtonSize_IS_Workbenches")

        self.gridLayout_31.addWidget(self.DefaultButtonSize_IS_Workbenches, 0, 1, 1, 1)

        self.label_16 = QLabel(self.SetupBox)
        self.label_16.setObjectName(u"label_16")

        self.gridLayout_31.addWidget(self.label_16, 0, 3, 1, 1)

        self.horizontalSpacer_8 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_31.addItem(self.horizontalSpacer_8, 0, 4, 1, 1)


        self.gridLayout_27.addLayout(self.gridLayout_31, 0, 0, 1, 3)

        self.WorkbenchList_IS = QListWidget(self.SetupBox)
        QListWidgetItem(self.WorkbenchList_IS)
        self.WorkbenchList_IS.setObjectName(u"WorkbenchList_IS")
        self.WorkbenchList_IS.setMinimumSize(QSize(300, 0))
        self.WorkbenchList_IS.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.WorkbenchList_IS.setSortingEnabled(True)

        self.gridLayout_27.addWidget(self.WorkbenchList_IS, 1, 0, 1, 3)

        self.GenerateSetup_IS_WorkBenches = QPushButton(self.SetupBox)
        self.GenerateSetup_IS_WorkBenches.setObjectName(u"GenerateSetup_IS_WorkBenches")

        self.gridLayout_27.addWidget(self.GenerateSetup_IS_WorkBenches, 2, 0, 1, 3)


        self.gridLayout_30.addWidget(self.SetupBox, 0, 1, 3, 1)

        self.groupBox_2 = QGroupBox(self.InItialSetup)
        self.groupBox_2.setObjectName(u"groupBox_2")
        self.gridLayout_45 = QGridLayout(self.groupBox_2)
        self.gridLayout_45.setObjectName(u"gridLayout_45")
        self.gridLayout_44 = QGridLayout()
        self.gridLayout_44.setObjectName(u"gridLayout_44")
        self.label_24 = QLabel(self.groupBox_2)
        self.label_24.setObjectName(u"label_24")
        sizePolicy2.setHeightForWidth(self.label_24.sizePolicy().hasHeightForWidth())
        self.label_24.setSizePolicy(sizePolicy2)
        self.label_24.setMinimumSize(QSize(120, 0))

        self.gridLayout_44.addWidget(self.label_24, 0, 0, 1, 1)

        self.DefaultButtonSize_IS_Panels = QComboBox(self.groupBox_2)
        self.DefaultButtonSize_IS_Panels.addItem("")
        self.DefaultButtonSize_IS_Panels.addItem("")
        self.DefaultButtonSize_IS_Panels.addItem("")
        self.DefaultButtonSize_IS_Panels.setObjectName(u"DefaultButtonSize_IS_Panels")

        self.gridLayout_44.addWidget(self.DefaultButtonSize_IS_Panels, 0, 1, 1, 1)

        self.label_25 = QLabel(self.groupBox_2)
        self.label_25.setObjectName(u"label_25")

        self.gridLayout_44.addWidget(self.label_25, 0, 3, 1, 1)

        self.horizontalSpacer_9 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_44.addItem(self.horizontalSpacer_9, 0, 4, 1, 1)


        self.gridLayout_45.addLayout(self.gridLayout_44, 0, 0, 1, 1)

        self.Panels_IS = QListWidget(self.groupBox_2)
        self.Panels_IS.setObjectName(u"Panels_IS")
        self.Panels_IS.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.Panels_IS.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.Panels_IS.setSortingEnabled(True)

        self.gridLayout_45.addWidget(self.Panels_IS, 1, 0, 1, 1)

        self.GenerateSetup_IS_Panels = QPushButton(self.groupBox_2)
        self.GenerateSetup_IS_Panels.setObjectName(u"GenerateSetup_IS_Panels")

        self.gridLayout_45.addWidget(self.GenerateSetup_IS_Panels, 2, 0, 1, 1)


        self.gridLayout_30.addWidget(self.groupBox_2, 0, 2, 3, 1)

        self.verticalSpacer_13 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_30.addItem(self.verticalSpacer_13, 2, 0, 1, 1)

        self.ExportBox = QGroupBox(self.InItialSetup)
        self.ExportBox.setObjectName(u"ExportBox")
        sizePolicy2.setHeightForWidth(self.ExportBox.sizePolicy().hasHeightForWidth())
        self.ExportBox.setSizePolicy(sizePolicy2)
        self.ExportBox.setMinimumSize(QSize(200, 0))
        self.gridLayout_29 = QGridLayout(self.ExportBox)
        self.gridLayout_29.setObjectName(u"gridLayout_29")
        self.groupBox_3 = QGroupBox(self.ExportBox)
        self.groupBox_3.setObjectName(u"groupBox_3")
        self.gridLayout_24 = QGridLayout(self.groupBox_3)
        self.gridLayout_24.setObjectName(u"gridLayout_24")
        self.ImportWorkbenchSelector_IS = QComboBox(self.groupBox_3)
        self.ImportWorkbenchSelector_IS.setObjectName(u"ImportWorkbenchSelector_IS")

        self.gridLayout_24.addWidget(self.ImportWorkbenchSelector_IS, 0, 0, 1, 1)

        self.ImportWorkbench_IS = QPushButton(self.groupBox_3)
        self.ImportWorkbench_IS.setObjectName(u"ImportWorkbench_IS")

        self.gridLayout_24.addWidget(self.ImportWorkbench_IS, 1, 0, 1, 1)


        self.gridLayout_29.addWidget(self.groupBox_3, 4, 0, 1, 1)

        self.Importlayout_IS = QPushButton(self.ExportBox)
        self.Importlayout_IS.setObjectName(u"Importlayout_IS")

        self.gridLayout_29.addWidget(self.Importlayout_IS, 0, 0, 1, 1)

        self.ExportLayout_IS = QPushButton(self.ExportBox)
        self.ExportLayout_IS.setObjectName(u"ExportLayout_IS")

        self.gridLayout_29.addWidget(self.ExportLayout_IS, 1, 0, 1, 1)

        self.ImportDropDownButtons_IS = QPushButton(self.ExportBox)
        self.ImportDropDownButtons_IS.setObjectName(u"ImportDropDownButtons_IS")

        self.gridLayout_29.addWidget(self.ImportDropDownButtons_IS, 3, 0, 1, 1)

        self.ImportCustomPanels_IS = QPushButton(self.ExportBox)
        self.ImportCustomPanels_IS.setObjectName(u"ImportCustomPanels_IS")

        self.gridLayout_29.addWidget(self.ImportCustomPanels_IS, 2, 0, 1, 1)


        self.gridLayout_30.addWidget(self.ExportBox, 0, 0, 1, 1)

        self.groupBox_4 = QGroupBox(self.InItialSetup)
        self.groupBox_4.setObjectName(u"groupBox_4")
        self.groupBox_4.setMinimumSize(QSize(0, 80))
        self.gridLayout_47 = QGridLayout(self.groupBox_4)
        self.gridLayout_47.setObjectName(u"gridLayout_47")
        self.CustomPanelPositionLeft = QRadioButton(self.groupBox_4)
        self.CustomPanelPositionLeft.setObjectName(u"CustomPanelPositionLeft")

        self.gridLayout_47.addWidget(self.CustomPanelPositionLeft, 0, 0, 1, 1)

        self.CustomPanelPositionRight = QRadioButton(self.groupBox_4)
        self.CustomPanelPositionRight.setObjectName(u"CustomPanelPositionRight")
        self.CustomPanelPositionRight.setChecked(True)

        self.gridLayout_47.addWidget(self.CustomPanelPositionRight, 1, 0, 1, 1)


        self.gridLayout_30.addWidget(self.groupBox_4, 1, 0, 1, 1)


        self.gridLayout_32.addLayout(self.gridLayout_30, 1, 0, 1, 1)

        self.label_37 = QLabel(self.InItialSetup)
        self.label_37.setObjectName(u"label_37")

        self.gridLayout_32.addWidget(self.label_37, 0, 0, 1, 1)

        self.tabWidget.addTab(self.InItialSetup, "")
        self.QAToolbars = QWidget()
        self.QAToolbars.setObjectName(u"QAToolbars")
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Preferred)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.QAToolbars.sizePolicy().hasHeightForWidth())
        self.QAToolbars.setSizePolicy(sizePolicy3)
        self.QAToolbars.setMinimumSize(QSize(550, 0))
        self.QAToolbars.setAutoFillBackground(True)
        self.gridLayout_52 = QGridLayout(self.QAToolbars)
        self.gridLayout_52.setObjectName(u"gridLayout_52")
        self.frame = QFrame(self.QAToolbars)
        self.frame.setObjectName(u"frame")
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.gridLayout_2 = QGridLayout(self.frame)
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.gridLayout_2.setContentsMargins(6, 6, 6, 6)
        self.gridLayout = QGridLayout()
        self.gridLayout.setObjectName(u"gridLayout")
        self.MoveUp_Command_QC = QToolButton(self.frame)
        self.MoveUp_Command_QC.setObjectName(u"MoveUp_Command_QC")
        self.MoveUp_Command_QC.setText(u"...")
        self.MoveUp_Command_QC.setArrowType(Qt.ArrowType.UpArrow)

        self.gridLayout.addWidget(self.MoveUp_Command_QC, 4, 0, 1, 1)

        self.MoveDown_Command_QC = QToolButton(self.frame)
        self.MoveDown_Command_QC.setObjectName(u"MoveDown_Command_QC")
        self.MoveDown_Command_QC.setText(u"...")
        self.MoveDown_Command_QC.setArrowType(Qt.ArrowType.DownArrow)

        self.gridLayout.addWidget(self.MoveDown_Command_QC, 5, 0, 1, 1)

        self.Remove_Command_QC = QToolButton(self.frame)
        self.Remove_Command_QC.setObjectName(u"Remove_Command_QC")
        self.Remove_Command_QC.setText(u"...")
        self.Remove_Command_QC.setArrowType(Qt.ArrowType.LeftArrow)

        self.gridLayout.addWidget(self.Remove_Command_QC, 2, 0, 1, 1)

        self.Add_Command_QC = QToolButton(self.frame)
        self.Add_Command_QC.setObjectName(u"Add_Command_QC")
        self.Add_Command_QC.setText(u"...")
        self.Add_Command_QC.setArrowType(Qt.ArrowType.RightArrow)

        self.gridLayout.addWidget(self.Add_Command_QC, 1, 0, 1, 1)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout.addItem(self.verticalSpacer, 6, 0, 1, 1)

        self.verticalSpacer_3 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout.addItem(self.verticalSpacer_3, 3, 0, 1, 1)

        self.verticalSpacer_2 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout.addItem(self.verticalSpacer_2, 0, 0, 1, 1)


        self.gridLayout_2.addLayout(self.gridLayout, 4, 1, 1, 1)

        self.gridLayout_10 = QGridLayout()
        self.gridLayout_10.setObjectName(u"gridLayout_10")
        self.label_3 = QLabel(self.frame)
        self.label_3.setObjectName(u"label_3")
        sizePolicy2.setHeightForWidth(self.label_3.sizePolicy().hasHeightForWidth())
        self.label_3.setSizePolicy(sizePolicy2)

        self.gridLayout_10.addWidget(self.label_3, 0, 0, 1, 1)

        self.ListCategory_QC = QComboBox(self.frame)
        self.ListCategory_QC.setObjectName(u"ListCategory_QC")
        self.ListCategory_QC.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_10.addWidget(self.ListCategory_QC, 0, 1, 1, 1)


        self.gridLayout_2.addLayout(self.gridLayout_10, 2, 0, 1, 3)

        self.SearchBar_QC = QLineEdit(self.frame)
        self.SearchBar_QC.setObjectName(u"SearchBar_QC")

        self.gridLayout_2.addWidget(self.SearchBar_QC, 0, 0, 1, 3)

        self.label_5 = QLabel(self.frame)
        self.label_5.setObjectName(u"label_5")

        self.gridLayout_2.addWidget(self.label_5, 3, 0, 1, 3)

        self.CommandsAvailable_QC = QListWidget(self.frame)
        __qlistwidgetitem = QListWidgetItem(self.CommandsAvailable_QC)
        __qlistwidgetitem.setCheckState(Qt.Checked)
        self.CommandsAvailable_QC.setObjectName(u"CommandsAvailable_QC")
        self.CommandsAvailable_QC.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.CommandsAvailable_QC.setSortingEnabled(True)

        self.gridLayout_2.addWidget(self.CommandsAvailable_QC, 4, 0, 1, 1)

        self.gridLayout_51 = QGridLayout()
        self.gridLayout_51.setObjectName(u"gridLayout_51")
        self.CommandsSelected_QC = QListWidget(self.frame)
        __qlistwidgetitem1 = QListWidgetItem(self.CommandsSelected_QC)
        __qlistwidgetitem1.setCheckState(Qt.Checked)
        self.CommandsSelected_QC.setObjectName(u"CommandsSelected_QC")
        self.CommandsSelected_QC.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.CommandsSelected_QC.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.CommandsSelected_QC.setMovement(QListView.Movement.Free)
        self.CommandsSelected_QC.setSortingEnabled(False)

        self.gridLayout_51.addWidget(self.CommandsSelected_QC, 0, 0, 1, 1)

        self.gridLayout_7 = QGridLayout()
        self.gridLayout_7.setObjectName(u"gridLayout_7")
        self.horizontalSpacer_6 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_7.addItem(self.horizontalSpacer_6, 0, 3, 1, 1)

        self.RemoveSeparator_QC = QPushButton(self.frame)
        self.RemoveSeparator_QC.setObjectName(u"RemoveSeparator_QC")
        self.RemoveSeparator_QC.setMinimumSize(QSize(100, 0))
        font1 = QFont()
        font1.setBold(False)
        font1.setStyleStrategy(QFont.NoAntialias)
        self.RemoveSeparator_QC.setFont(font1)

        self.gridLayout_7.addWidget(self.RemoveSeparator_QC, 0, 2, 1, 1)

        self.AddSeparator_QC = QPushButton(self.frame)
        self.AddSeparator_QC.setObjectName(u"AddSeparator_QC")
        self.AddSeparator_QC.setMinimumSize(QSize(100, 0))
        self.AddSeparator_QC.setFont(font1)

        self.gridLayout_7.addWidget(self.AddSeparator_QC, 0, 1, 1, 1)

        self.horizontalSpacer_7 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_7.addItem(self.horizontalSpacer_7, 0, 0, 1, 1)


        self.gridLayout_51.addLayout(self.gridLayout_7, 1, 0, 1, 1)


        self.gridLayout_2.addLayout(self.gridLayout_51, 4, 2, 1, 1)


        self.gridLayout_52.addWidget(self.frame, 1, 0, 1, 1)

        self.label_38 = QLabel(self.QAToolbars)
        self.label_38.setObjectName(u"label_38")

        self.gridLayout_52.addWidget(self.label_38, 0, 0, 1, 1)

        self.tabWidget.addTab(self.QAToolbars, "")
        self.Toolbars = QWidget()
        self.Toolbars.setObjectName(u"Toolbars")
        self.Toolbars.setAutoFillBackground(True)
        self.gridLayout_22 = QGridLayout(self.Toolbars)
        self.gridLayout_22.setObjectName(u"gridLayout_22")
        self.frame_6 = QFrame(self.Toolbars)
        self.frame_6.setObjectName(u"frame_6")
        self.frame_6.setFrameShape(QFrame.Shape.StyledPanel)
        self.gridLayout_17 = QGridLayout(self.frame_6)
        self.gridLayout_17.setObjectName(u"gridLayout_17")
        self.gridLayout_17.setContentsMargins(6, 6, 6, 6)
        self.PanelsToExclude_EP = QListWidget(self.frame_6)
        __qlistwidgetitem2 = QListWidgetItem(self.PanelsToExclude_EP)
        __qlistwidgetitem2.setCheckState(Qt.Checked)
        self.PanelsToExclude_EP.setObjectName(u"PanelsToExclude_EP")
        self.PanelsToExclude_EP.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.PanelsToExclude_EP.setSortingEnabled(True)

        self.gridLayout_17.addWidget(self.PanelsToExclude_EP, 3, 0, 1, 1)

        self.gridLayout_18 = QGridLayout()
        self.gridLayout_18.setObjectName(u"gridLayout_18")
        self.verticalSpacer_15 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_18.addItem(self.verticalSpacer_15, 0, 0, 1, 1)

        self.verticalSpacer_16 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_18.addItem(self.verticalSpacer_16, 3, 0, 1, 1)

        self.RemovePanel_EP = QToolButton(self.frame_6)
        self.RemovePanel_EP.setObjectName(u"RemovePanel_EP")
        self.RemovePanel_EP.setArrowType(Qt.ArrowType.LeftArrow)

        self.gridLayout_18.addWidget(self.RemovePanel_EP, 2, 0, 1, 1)

        self.AddPanel_EP = QToolButton(self.frame_6)
        self.AddPanel_EP.setObjectName(u"AddPanel_EP")
        self.AddPanel_EP.setAutoRaise(False)
        self.AddPanel_EP.setArrowType(Qt.ArrowType.RightArrow)

        self.gridLayout_18.addWidget(self.AddPanel_EP, 1, 0, 1, 1)


        self.gridLayout_17.addLayout(self.gridLayout_18, 3, 1, 1, 1)

        self.label_13 = QLabel(self.frame_6)
        self.label_13.setObjectName(u"label_13")

        self.gridLayout_17.addWidget(self.label_13, 2, 0, 1, 3)

        self.PanelsExcluded_EP = QListWidget(self.frame_6)
        __qlistwidgetitem3 = QListWidgetItem(self.PanelsExcluded_EP)
        __qlistwidgetitem3.setCheckState(Qt.Checked)
        self.PanelsExcluded_EP.setObjectName(u"PanelsExcluded_EP")
        self.PanelsExcluded_EP.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.PanelsExcluded_EP.setMovement(QListView.Movement.Free)
        self.PanelsExcluded_EP.setSortingEnabled(True)

        self.gridLayout_17.addWidget(self.PanelsExcluded_EP, 3, 2, 1, 1)

        self.gridLayout_11 = QGridLayout()
        self.gridLayout_11.setObjectName(u"gridLayout_11")
        self.label_8 = QLabel(self.frame_6)
        self.label_8.setObjectName(u"label_8")
        sizePolicy2.setHeightForWidth(self.label_8.sizePolicy().hasHeightForWidth())
        self.label_8.setSizePolicy(sizePolicy2)

        self.gridLayout_11.addWidget(self.label_8, 0, 0, 1, 1)

        self.ListCategory_EP = QComboBox(self.frame_6)
        self.ListCategory_EP.setObjectName(u"ListCategory_EP")
        self.ListCategory_EP.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_11.addWidget(self.ListCategory_EP, 0, 1, 1, 1)


        self.gridLayout_17.addLayout(self.gridLayout_11, 1, 0, 1, 3)

        self.SearchBar_EP = QLineEdit(self.frame_6)
        self.SearchBar_EP.setObjectName(u"SearchBar_EP")

        self.gridLayout_17.addWidget(self.SearchBar_EP, 0, 0, 1, 3)


        self.gridLayout_22.addWidget(self.frame_6, 1, 0, 1, 1)

        self.label_39 = QLabel(self.Toolbars)
        self.label_39.setObjectName(u"label_39")

        self.gridLayout_22.addWidget(self.label_39, 0, 0, 1, 1)

        self.tabWidget.addTab(self.Toolbars, "")
        self.Workbenches = QWidget()
        self.Workbenches.setObjectName(u"Workbenches")
        self.Workbenches.setAutoFillBackground(True)
        self.gridLayout_23 = QGridLayout(self.Workbenches)
        self.gridLayout_23.setObjectName(u"gridLayout_23")
        self.frame1 = QFrame(self.Workbenches)
        self.frame1.setObjectName(u"frame1")
        self.frame1.setFrameShape(QFrame.Shape.StyledPanel)
        self.gridLayout_3 = QGridLayout(self.frame1)
        self.gridLayout_3.setObjectName(u"gridLayout_3")
        self.gridLayout_3.setContentsMargins(6, 6, 6, 6)
        self.WorkbenchesAvailable_IW = QListWidget(self.frame1)
        __qlistwidgetitem4 = QListWidgetItem(self.WorkbenchesAvailable_IW)
        __qlistwidgetitem4.setCheckState(Qt.Checked)
        self.WorkbenchesAvailable_IW.setObjectName(u"WorkbenchesAvailable_IW")
        self.WorkbenchesAvailable_IW.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.WorkbenchesAvailable_IW.setSortingEnabled(False)

        self.gridLayout_3.addWidget(self.WorkbenchesAvailable_IW, 2, 0, 1, 1)

        self.label_6 = QLabel(self.frame1)
        self.label_6.setObjectName(u"label_6")

        self.gridLayout_3.addWidget(self.label_6, 1, 0, 1, 3)

        self.WorkbenchesSelected_IW = QListWidget(self.frame1)
        __qlistwidgetitem5 = QListWidgetItem(self.WorkbenchesSelected_IW)
        __qlistwidgetitem5.setCheckState(Qt.Checked)
        self.WorkbenchesSelected_IW.setObjectName(u"WorkbenchesSelected_IW")
        self.WorkbenchesSelected_IW.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.WorkbenchesSelected_IW.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.WorkbenchesSelected_IW.setMovement(QListView.Movement.Free)
        self.WorkbenchesSelected_IW.setSortingEnabled(False)

        self.gridLayout_3.addWidget(self.WorkbenchesSelected_IW, 2, 2, 1, 1)

        self.gridLayout_4 = QGridLayout()
        self.gridLayout_4.setObjectName(u"gridLayout_4")
        self.RemoveWorkbench_IW = QToolButton(self.frame1)
        self.RemoveWorkbench_IW.setObjectName(u"RemoveWorkbench_IW")
        self.RemoveWorkbench_IW.setText(u"...")
        self.RemoveWorkbench_IW.setArrowType(Qt.ArrowType.LeftArrow)

        self.gridLayout_4.addWidget(self.RemoveWorkbench_IW, 5, 0, 1, 1)

        self.verticalSpacer_5 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_4.addItem(self.verticalSpacer_5, 9, 0, 1, 1)

        self.verticalSpacer_4 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_4.addItem(self.verticalSpacer_4, 0, 0, 1, 1)

        self.AddWorkbench_IW = QToolButton(self.frame1)
        self.AddWorkbench_IW.setObjectName(u"AddWorkbench_IW")
        self.AddWorkbench_IW.setText(u"...")
        self.AddWorkbench_IW.setArrowType(Qt.ArrowType.RightArrow)

        self.gridLayout_4.addWidget(self.AddWorkbench_IW, 4, 0, 1, 1)

        self.verticalSpacer_23 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_4.addItem(self.verticalSpacer_23, 6, 0, 1, 1)

        self.MoveUpWorkbench_IW = QToolButton(self.frame1)
        self.MoveUpWorkbench_IW.setObjectName(u"MoveUpWorkbench_IW")
        self.MoveUpWorkbench_IW.setArrowType(Qt.ArrowType.UpArrow)

        self.gridLayout_4.addWidget(self.MoveUpWorkbench_IW, 7, 0, 1, 1)

        self.MoveDownWorkbench_IW = QToolButton(self.frame1)
        self.MoveDownWorkbench_IW.setObjectName(u"MoveDownWorkbench_IW")
        self.MoveDownWorkbench_IW.setArrowType(Qt.ArrowType.DownArrow)

        self.gridLayout_4.addWidget(self.MoveDownWorkbench_IW, 8, 0, 1, 1)


        self.gridLayout_3.addLayout(self.gridLayout_4, 2, 1, 1, 1)


        self.gridLayout_23.addWidget(self.frame1, 1, 0, 1, 1)

        self.label_40 = QLabel(self.Workbenches)
        self.label_40.setObjectName(u"label_40")

        self.gridLayout_23.addWidget(self.label_40, 0, 0, 1, 1)

        self.tabWidget.addTab(self.Workbenches, "")
        self.CombineToolbars = QWidget()
        self.CombineToolbars.setObjectName(u"CombineToolbars")
        sizePolicy4 = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Preferred)
        sizePolicy4.setHorizontalStretch(0)
        sizePolicy4.setVerticalStretch(0)
        sizePolicy4.setHeightForWidth(self.CombineToolbars.sizePolicy().hasHeightForWidth())
        self.CombineToolbars.setSizePolicy(sizePolicy4)
        self.CombineToolbars.setMinimumSize(QSize(550, 0))
        self.gridLayout_21 = QGridLayout(self.CombineToolbars)
        self.gridLayout_21.setObjectName(u"gridLayout_21")
        self.gridLayout_8 = QGridLayout()
        self.gridLayout_8.setObjectName(u"gridLayout_8")
        self.gridLayout_8.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.gridLayout_8.setContentsMargins(6, 6, 6, 6)
        self.label_9 = QLabel(self.CombineToolbars)
        self.label_9.setObjectName(u"label_9")
        sizePolicy2.setHeightForWidth(self.label_9.sizePolicy().hasHeightForWidth())
        self.label_9.setSizePolicy(sizePolicy2)

        self.gridLayout_8.addWidget(self.label_9, 0, 0, 1, 1)

        self.RemovePanel_CP = QPushButton(self.CombineToolbars)
        self.RemovePanel_CP.setObjectName(u"RemovePanel_CP")
        sizePolicy5 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy5.setHorizontalStretch(0)
        sizePolicy5.setVerticalStretch(0)
        sizePolicy5.setHeightForWidth(self.RemovePanel_CP.sizePolicy().hasHeightForWidth())
        self.RemovePanel_CP.setSizePolicy(sizePolicy5)
        self.RemovePanel_CP.setMinimumSize(QSize(100, 0))
        self.RemovePanel_CP.setBaseSize(QSize(15, 0))

        self.gridLayout_8.addWidget(self.RemovePanel_CP, 0, 3, 1, 1)

        self.label_7 = QLabel(self.CombineToolbars)
        self.label_7.setObjectName(u"label_7")
        sizePolicy2.setHeightForWidth(self.label_7.sizePolicy().hasHeightForWidth())
        self.label_7.setSizePolicy(sizePolicy2)

        self.gridLayout_8.addWidget(self.label_7, 1, 0, 1, 1)

        self.WorkbenchList_CP = QComboBox(self.CombineToolbars)
        self.WorkbenchList_CP.setObjectName(u"WorkbenchList_CP")
        sizePolicy6 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy6.setHorizontalStretch(0)
        sizePolicy6.setVerticalStretch(0)
        sizePolicy6.setHeightForWidth(self.WorkbenchList_CP.sizePolicy().hasHeightForWidth())
        self.WorkbenchList_CP.setSizePolicy(sizePolicy6)
        self.WorkbenchList_CP.setMinimumSize(QSize(0, 0))
        self.WorkbenchList_CP.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_8.addWidget(self.WorkbenchList_CP, 1, 1, 1, 2)

        self.label_10 = QLabel(self.CombineToolbars)
        self.label_10.setObjectName(u"label_10")
        sizePolicy2.setHeightForWidth(self.label_10.sizePolicy().hasHeightForWidth())
        self.label_10.setSizePolicy(sizePolicy2)

        self.gridLayout_8.addWidget(self.label_10, 2, 0, 2, 1)

        self.CustomToolbarSelector_CP = QComboBox(self.CombineToolbars)
        self.CustomToolbarSelector_CP.setObjectName(u"CustomToolbarSelector_CP")
        sizePolicy6.setHeightForWidth(self.CustomToolbarSelector_CP.sizePolicy().hasHeightForWidth())
        self.CustomToolbarSelector_CP.setSizePolicy(sizePolicy6)
        self.CustomToolbarSelector_CP.setMinimumSize(QSize(150, 0))
        self.CustomToolbarSelector_CP.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_8.addWidget(self.CustomToolbarSelector_CP, 0, 1, 1, 2)

        self.PanelName_CP = QLineEdit(self.CombineToolbars)
        self.PanelName_CP.setObjectName(u"PanelName_CP")
        sizePolicy6.setHeightForWidth(self.PanelName_CP.sizePolicy().hasHeightForWidth())
        self.PanelName_CP.setSizePolicy(sizePolicy6)
        self.PanelName_CP.setMinimumSize(QSize(120, 0))

        self.gridLayout_8.addWidget(self.PanelName_CP, 2, 1, 2, 2)


        self.gridLayout_21.addLayout(self.gridLayout_8, 1, 0, 1, 1)

        self.groupBox_31 = QGroupBox(self.CombineToolbars)
        self.groupBox_31.setObjectName(u"groupBox_31")
        self.groupBox_31.setSizeIncrement(QSize(0, 0))
        self.gridLayout_9 = QGridLayout(self.groupBox_31)
        self.gridLayout_9.setObjectName(u"gridLayout_9")
        self.gridLayout_9.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.gridLayout_9.setContentsMargins(6, 6, 6, 6)
        self.label_11 = QLabel(self.groupBox_31)
        self.label_11.setObjectName(u"label_11")

        self.gridLayout_9.addWidget(self.label_11, 0, 0, 1, 3)

        self.PanelAvailable_CP = QListWidget(self.groupBox_31)
        __qlistwidgetitem6 = QListWidgetItem(self.PanelAvailable_CP)
        __qlistwidgetitem6.setCheckState(Qt.Checked)
        self.PanelAvailable_CP.setObjectName(u"PanelAvailable_CP")
        self.PanelAvailable_CP.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.PanelAvailable_CP.setSortingEnabled(True)

        self.gridLayout_9.addWidget(self.PanelAvailable_CP, 1, 0, 1, 1)

        self.gridLayout_48 = QGridLayout()
        self.gridLayout_48.setObjectName(u"gridLayout_48")
        self.PanelSelected_CP = QListWidget(self.groupBox_31)
        __qlistwidgetitem7 = QListWidgetItem(self.PanelSelected_CP)
        __qlistwidgetitem7.setCheckState(Qt.Checked)
        self.PanelSelected_CP.setObjectName(u"PanelSelected_CP")
        self.PanelSelected_CP.setDefaultDropAction(Qt.DropAction.CopyAction)
        self.PanelSelected_CP.setMovement(QListView.Movement.Free)
        self.PanelSelected_CP.setViewMode(QListView.ViewMode.ListMode)
        self.PanelSelected_CP.setSortingEnabled(False)

        self.gridLayout_48.addWidget(self.PanelSelected_CP, 0, 0, 1, 1)

        self.AddCustomPanel_CP = QPushButton(self.groupBox_31)
        self.AddCustomPanel_CP.setObjectName(u"AddCustomPanel_CP")
        sizePolicy7 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy7.setHorizontalStretch(0)
        sizePolicy7.setVerticalStretch(0)
        sizePolicy7.setHeightForWidth(self.AddCustomPanel_CP.sizePolicy().hasHeightForWidth())
        self.AddCustomPanel_CP.setSizePolicy(sizePolicy7)
        self.AddCustomPanel_CP.setMinimumSize(QSize(10, 0))
        self.AddCustomPanel_CP.setBaseSize(QSize(15, 0))

        self.gridLayout_48.addWidget(self.AddCustomPanel_CP, 1, 0, 1, 1)


        self.gridLayout_9.addLayout(self.gridLayout_48, 1, 2, 1, 1)

        self.gridLayout_12 = QGridLayout()
        self.gridLayout_12.setObjectName(u"gridLayout_12")
        self.verticalSpacer_7 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_12.addItem(self.verticalSpacer_7, 5, 0, 1, 1)

        self.MoveUpPanelCommand_CP = QToolButton(self.groupBox_31)
        self.MoveUpPanelCommand_CP.setObjectName(u"MoveUpPanelCommand_CP")
        self.MoveUpPanelCommand_CP.setText(u"...")
        self.MoveUpPanelCommand_CP.setArrowType(Qt.ArrowType.UpArrow)

        self.gridLayout_12.addWidget(self.MoveUpPanelCommand_CP, 3, 0, 1, 1)

        self.AddPanel_CP = QToolButton(self.groupBox_31)
        self.AddPanel_CP.setObjectName(u"AddPanel_CP")
        self.AddPanel_CP.setText(u"...")
        self.AddPanel_CP.setArrowType(Qt.ArrowType.RightArrow)

        self.gridLayout_12.addWidget(self.AddPanel_CP, 1, 0, 1, 1)

        self.verticalSpacer_10 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_12.addItem(self.verticalSpacer_10, 2, 0, 1, 1)

        self.verticalSpacer_6 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_12.addItem(self.verticalSpacer_6, 0, 0, 1, 1)

        self.MoveDownPanelCommand_CP = QToolButton(self.groupBox_31)
        self.MoveDownPanelCommand_CP.setObjectName(u"MoveDownPanelCommand_CP")
        self.MoveDownPanelCommand_CP.setText(u"...")
        self.MoveDownPanelCommand_CP.setArrowType(Qt.ArrowType.DownArrow)

        self.gridLayout_12.addWidget(self.MoveDownPanelCommand_CP, 4, 0, 1, 1)


        self.gridLayout_9.addLayout(self.gridLayout_12, 1, 1, 1, 1)


        self.gridLayout_21.addWidget(self.groupBox_31, 2, 0, 1, 1)

        self.label_34 = QLabel(self.CombineToolbars)
        self.label_34.setObjectName(u"label_34")

        self.gridLayout_21.addWidget(self.label_34, 0, 0, 1, 1)

        self.tabWidget.addTab(self.CombineToolbars, "")
        self.DropDownButtons = QWidget()
        self.DropDownButtons.setObjectName(u"DropDownButtons")
        self.gridLayout_43 = QGridLayout(self.DropDownButtons)
        self.gridLayout_43.setObjectName(u"gridLayout_43")
        self.groupBox_5 = QGroupBox(self.DropDownButtons)
        self.groupBox_5.setObjectName(u"groupBox_5")
        self.gridLayout_50 = QGridLayout(self.groupBox_5)
        self.gridLayout_50.setObjectName(u"gridLayout_50")
        self.gridLayout_40 = QGridLayout()
        self.gridLayout_40.setObjectName(u"gridLayout_40")
        self.SearchBar_DDB = QLineEdit(self.groupBox_5)
        self.SearchBar_DDB.setObjectName(u"SearchBar_DDB")

        self.gridLayout_40.addWidget(self.SearchBar_DDB, 0, 0, 1, 1)

        self.CommandsAvailable_DDB = QListWidget(self.groupBox_5)
        __qlistwidgetitem8 = QListWidgetItem(self.CommandsAvailable_DDB)
        __qlistwidgetitem8.setCheckState(Qt.Checked)
        self.CommandsAvailable_DDB.setObjectName(u"CommandsAvailable_DDB")
        self.CommandsAvailable_DDB.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.CommandsAvailable_DDB.setSortingEnabled(True)

        self.gridLayout_40.addWidget(self.CommandsAvailable_DDB, 2, 0, 1, 1)

        self.gridLayout_41 = QGridLayout()
        self.gridLayout_41.setObjectName(u"gridLayout_41")
        self.label_22 = QLabel(self.groupBox_5)
        self.label_22.setObjectName(u"label_22")
        sizePolicy2.setHeightForWidth(self.label_22.sizePolicy().hasHeightForWidth())
        self.label_22.setSizePolicy(sizePolicy2)

        self.gridLayout_41.addWidget(self.label_22, 0, 0, 1, 1)

        self.ListCategory_DDB = QComboBox(self.groupBox_5)
        self.ListCategory_DDB.setObjectName(u"ListCategory_DDB")
        self.ListCategory_DDB.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_41.addWidget(self.ListCategory_DDB, 0, 1, 1, 1)


        self.gridLayout_40.addLayout(self.gridLayout_41, 1, 0, 1, 1)


        self.gridLayout_50.addLayout(self.gridLayout_40, 1, 0, 1, 1)

        self.gridLayout_42 = QGridLayout()
        self.gridLayout_42.setObjectName(u"gridLayout_42")
        self.verticalSpacer_19 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_42.addItem(self.verticalSpacer_19, 4, 0, 1, 1)

        self.MoveUpCommand_DDB = QToolButton(self.groupBox_5)
        self.MoveUpCommand_DDB.setObjectName(u"MoveUpCommand_DDB")
        self.MoveUpCommand_DDB.setText(u"...")
        self.MoveUpCommand_DDB.setArrowType(Qt.ArrowType.UpArrow)

        self.gridLayout_42.addWidget(self.MoveUpCommand_DDB, 5, 0, 1, 1)

        self.verticalSpacer_21 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_42.addItem(self.verticalSpacer_21, 7, 0, 1, 1)

        self.RemoveCommand_DDB = QToolButton(self.groupBox_5)
        self.RemoveCommand_DDB.setObjectName(u"RemoveCommand_DDB")
        self.RemoveCommand_DDB.setText(u"...")
        self.RemoveCommand_DDB.setArrowType(Qt.ArrowType.LeftArrow)

        self.gridLayout_42.addWidget(self.RemoveCommand_DDB, 2, 0, 1, 1)

        self.MoveDownCommand_DDB = QToolButton(self.groupBox_5)
        self.MoveDownCommand_DDB.setObjectName(u"MoveDownCommand_DDB")
        self.MoveDownCommand_DDB.setText(u"...")
        self.MoveDownCommand_DDB.setArrowType(Qt.ArrowType.DownArrow)

        self.gridLayout_42.addWidget(self.MoveDownCommand_DDB, 6, 0, 1, 1)

        self.verticalSpacer_20 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_42.addItem(self.verticalSpacer_20, 0, 0, 1, 1)

        self.AddCommand_DDB = QToolButton(self.groupBox_5)
        self.AddCommand_DDB.setObjectName(u"AddCommand_DDB")
        self.AddCommand_DDB.setText(u"...")
        self.AddCommand_DDB.setArrowType(Qt.ArrowType.RightArrow)

        self.gridLayout_42.addWidget(self.AddCommand_DDB, 1, 0, 1, 1)


        self.gridLayout_50.addLayout(self.gridLayout_42, 1, 1, 1, 1)

        self.gridLayout_36 = QGridLayout()
        self.gridLayout_36.setObjectName(u"gridLayout_36")
        self.RemoveControl_DDB = QPushButton(self.groupBox_5)
        self.RemoveControl_DDB.setObjectName(u"RemoveControl_DDB")
        sizePolicy5.setHeightForWidth(self.RemoveControl_DDB.sizePolicy().hasHeightForWidth())
        self.RemoveControl_DDB.setSizePolicy(sizePolicy5)
        self.RemoveControl_DDB.setMinimumSize(QSize(120, 0))

        self.gridLayout_36.addWidget(self.RemoveControl_DDB, 0, 1, 1, 1)

        self.NewControl_DDB = QListWidget(self.groupBox_5)
        __qlistwidgetitem9 = QListWidgetItem(self.NewControl_DDB)
        __qlistwidgetitem9.setCheckState(Qt.Checked)
        self.NewControl_DDB.setObjectName(u"NewControl_DDB")
        sizePolicy1.setHeightForWidth(self.NewControl_DDB.sizePolicy().hasHeightForWidth())
        self.NewControl_DDB.setSizePolicy(sizePolicy1)
        self.NewControl_DDB.setMinimumSize(QSize(300, 0))
        self.NewControl_DDB.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.NewControl_DDB.setSortingEnabled(False)

        self.gridLayout_36.addWidget(self.NewControl_DDB, 3, 0, 1, 2)

        self.CreateControl_DDB = QPushButton(self.groupBox_5)
        self.CreateControl_DDB.setObjectName(u"CreateControl_DDB")

        self.gridLayout_36.addWidget(self.CreateControl_DDB, 4, 0, 1, 2)

        self.CommandList_DDB = QComboBox(self.groupBox_5)
        self.CommandList_DDB.setObjectName(u"CommandList_DDB")

        self.gridLayout_36.addWidget(self.CommandList_DDB, 0, 0, 1, 1)

        self.ControlName_DDB = QLineEdit(self.groupBox_5)
        self.ControlName_DDB.setObjectName(u"ControlName_DDB")

        self.gridLayout_36.addWidget(self.ControlName_DDB, 1, 0, 1, 1)


        self.gridLayout_50.addLayout(self.gridLayout_36, 1, 2, 1, 1)


        self.gridLayout_43.addWidget(self.groupBox_5, 1, 3, 1, 1)

        self.label_23 = QLabel(self.DropDownButtons)
        self.label_23.setObjectName(u"label_23")
        self.label_23.setWordWrap(True)

        self.gridLayout_43.addWidget(self.label_23, 0, 3, 1, 1)

        self.tabWidget.addTab(self.DropDownButtons, "")
        self.CreateNewPanels = QWidget()
        self.CreateNewPanels.setObjectName(u"CreateNewPanels")
        self.gridLayout_35 = QGridLayout(self.CreateNewPanels)
        self.gridLayout_35.setObjectName(u"gridLayout_35")
        self.groupBox = QGroupBox(self.CreateNewPanels)
        self.groupBox.setObjectName(u"groupBox")
        self.gridLayout_37 = QGridLayout(self.groupBox)
        self.gridLayout_37.setObjectName(u"gridLayout_37")
        self.gridLayout_34 = QGridLayout()
        self.gridLayout_34.setObjectName(u"gridLayout_34")
        self.verticalSpacer_14 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_34.addItem(self.verticalSpacer_14, 4, 0, 1, 1)

        self.MoveDownPanelCommand_NP = QToolButton(self.groupBox)
        self.MoveDownPanelCommand_NP.setObjectName(u"MoveDownPanelCommand_NP")
        self.MoveDownPanelCommand_NP.setText(u"...")
        self.MoveDownPanelCommand_NP.setArrowType(Qt.ArrowType.DownArrow)

        self.gridLayout_34.addWidget(self.MoveDownPanelCommand_NP, 6, 0, 1, 1)

        self.MoveUpPanelCommand_NP = QToolButton(self.groupBox)
        self.MoveUpPanelCommand_NP.setObjectName(u"MoveUpPanelCommand_NP")
        self.MoveUpPanelCommand_NP.setText(u"...")
        self.MoveUpPanelCommand_NP.setArrowType(Qt.ArrowType.UpArrow)

        self.gridLayout_34.addWidget(self.MoveUpPanelCommand_NP, 5, 0, 1, 1)

        self.verticalSpacer_18 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_34.addItem(self.verticalSpacer_18, 7, 0, 1, 1)

        self.verticalSpacer_17 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_34.addItem(self.verticalSpacer_17, 0, 0, 1, 1)

        self.RemovePanelCommand_NP = QToolButton(self.groupBox)
        self.RemovePanelCommand_NP.setObjectName(u"RemovePanelCommand_NP")
        self.RemovePanelCommand_NP.setText(u"...")
        self.RemovePanelCommand_NP.setArrowType(Qt.ArrowType.LeftArrow)

        self.gridLayout_34.addWidget(self.RemovePanelCommand_NP, 2, 0, 1, 1)

        self.AddPanelCommand_NP = QToolButton(self.groupBox)
        self.AddPanelCommand_NP.setObjectName(u"AddPanelCommand_NP")
        self.AddPanelCommand_NP.setText(u"...")
        self.AddPanelCommand_NP.setArrowType(Qt.ArrowType.RightArrow)

        self.gridLayout_34.addWidget(self.AddPanelCommand_NP, 1, 0, 1, 1)


        self.gridLayout_37.addLayout(self.gridLayout_34, 2, 1, 1, 1)

        self.label_20 = QLabel(self.groupBox)
        self.label_20.setObjectName(u"label_20")

        self.gridLayout_37.addWidget(self.label_20, 0, 0, 2, 1)

        self.gridLayout_38 = QGridLayout()
        self.gridLayout_38.setObjectName(u"gridLayout_38")
        self.SearchBar_NP = QLineEdit(self.groupBox)
        self.SearchBar_NP.setObjectName(u"SearchBar_NP")

        self.gridLayout_38.addWidget(self.SearchBar_NP, 0, 0, 1, 1)

        self.CommandsAvailable_NP = QListWidget(self.groupBox)
        __qlistwidgetitem10 = QListWidgetItem(self.CommandsAvailable_NP)
        __qlistwidgetitem10.setCheckState(Qt.Checked)
        self.CommandsAvailable_NP.setObjectName(u"CommandsAvailable_NP")
        self.CommandsAvailable_NP.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.CommandsAvailable_NP.setSortingEnabled(True)

        self.gridLayout_38.addWidget(self.CommandsAvailable_NP, 2, 0, 1, 1)

        self.gridLayout_39 = QGridLayout()
        self.gridLayout_39.setObjectName(u"gridLayout_39")
        self.label_21 = QLabel(self.groupBox)
        self.label_21.setObjectName(u"label_21")
        sizePolicy2.setHeightForWidth(self.label_21.sizePolicy().hasHeightForWidth())
        self.label_21.setSizePolicy(sizePolicy2)

        self.gridLayout_39.addWidget(self.label_21, 0, 0, 1, 1)

        self.ListCategory_NP = QComboBox(self.groupBox)
        self.ListCategory_NP.setObjectName(u"ListCategory_NP")
        self.ListCategory_NP.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_39.addWidget(self.ListCategory_NP, 0, 1, 1, 1)


        self.gridLayout_38.addLayout(self.gridLayout_39, 1, 0, 1, 1)


        self.gridLayout_37.addLayout(self.gridLayout_38, 2, 0, 1, 1)

        self.gridLayout_46 = QGridLayout()
        self.gridLayout_46.setObjectName(u"gridLayout_46")
        self.NewPanel_NP = QListWidget(self.groupBox)
        __qlistwidgetitem11 = QListWidgetItem(self.NewPanel_NP)
        __qlistwidgetitem11.setCheckState(Qt.Checked)
        self.NewPanel_NP.setObjectName(u"NewPanel_NP")
        self.NewPanel_NP.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.NewPanel_NP.setSortingEnabled(False)

        self.gridLayout_46.addWidget(self.NewPanel_NP, 0, 0, 1, 1)

        self.AddCustomToolbar_NP = QPushButton(self.groupBox)
        self.AddCustomToolbar_NP.setObjectName(u"AddCustomToolbar_NP")
        sizePolicy7.setHeightForWidth(self.AddCustomToolbar_NP.sizePolicy().hasHeightForWidth())
        self.AddCustomToolbar_NP.setSizePolicy(sizePolicy7)
        self.AddCustomToolbar_NP.setMinimumSize(QSize(10, 0))
        self.AddCustomToolbar_NP.setBaseSize(QSize(15, 0))

        self.gridLayout_46.addWidget(self.AddCustomToolbar_NP, 1, 0, 1, 1)


        self.gridLayout_37.addLayout(self.gridLayout_46, 2, 2, 1, 1)


        self.gridLayout_35.addWidget(self.groupBox, 2, 0, 1, 1)

        self.gridLayout_33 = QGridLayout()
        self.gridLayout_33.setObjectName(u"gridLayout_33")
        self.gridLayout_33.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.gridLayout_33.setContentsMargins(6, 6, 6, 6)
        self.CustomToolbarSelector_NP = QComboBox(self.CreateNewPanels)
        self.CustomToolbarSelector_NP.setObjectName(u"CustomToolbarSelector_NP")
        sizePolicy6.setHeightForWidth(self.CustomToolbarSelector_NP.sizePolicy().hasHeightForWidth())
        self.CustomToolbarSelector_NP.setSizePolicy(sizePolicy6)
        self.CustomToolbarSelector_NP.setMinimumSize(QSize(150, 0))
        self.CustomToolbarSelector_NP.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_33.addWidget(self.CustomToolbarSelector_NP, 0, 1, 1, 2)

        self.PanelName_NP = QLineEdit(self.CreateNewPanels)
        self.PanelName_NP.setObjectName(u"PanelName_NP")
        sizePolicy6.setHeightForWidth(self.PanelName_NP.sizePolicy().hasHeightForWidth())
        self.PanelName_NP.setSizePolicy(sizePolicy6)
        self.PanelName_NP.setMinimumSize(QSize(120, 0))

        self.gridLayout_33.addWidget(self.PanelName_NP, 2, 1, 2, 2)

        self.label_17 = QLabel(self.CreateNewPanels)
        self.label_17.setObjectName(u"label_17")
        sizePolicy2.setHeightForWidth(self.label_17.sizePolicy().hasHeightForWidth())
        self.label_17.setSizePolicy(sizePolicy2)

        self.gridLayout_33.addWidget(self.label_17, 1, 0, 1, 1)

        self.label_18 = QLabel(self.CreateNewPanels)
        self.label_18.setObjectName(u"label_18")
        sizePolicy2.setHeightForWidth(self.label_18.sizePolicy().hasHeightForWidth())
        self.label_18.setSizePolicy(sizePolicy2)

        self.gridLayout_33.addWidget(self.label_18, 0, 0, 1, 1)

        self.WorkbenchList_NP = QComboBox(self.CreateNewPanels)
        self.WorkbenchList_NP.setObjectName(u"WorkbenchList_NP")
        sizePolicy6.setHeightForWidth(self.WorkbenchList_NP.sizePolicy().hasHeightForWidth())
        self.WorkbenchList_NP.setSizePolicy(sizePolicy6)
        self.WorkbenchList_NP.setMinimumSize(QSize(0, 0))
        self.WorkbenchList_NP.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_33.addWidget(self.WorkbenchList_NP, 1, 1, 1, 2)

        self.RemovePanel_NP = QPushButton(self.CreateNewPanels)
        self.RemovePanel_NP.setObjectName(u"RemovePanel_NP")
        sizePolicy5.setHeightForWidth(self.RemovePanel_NP.sizePolicy().hasHeightForWidth())
        self.RemovePanel_NP.setSizePolicy(sizePolicy5)
        self.RemovePanel_NP.setMinimumSize(QSize(100, 0))
        self.RemovePanel_NP.setBaseSize(QSize(15, 0))

        self.gridLayout_33.addWidget(self.RemovePanel_NP, 0, 3, 1, 1)

        self.label_19 = QLabel(self.CreateNewPanels)
        self.label_19.setObjectName(u"label_19")
        sizePolicy2.setHeightForWidth(self.label_19.sizePolicy().hasHeightForWidth())
        self.label_19.setSizePolicy(sizePolicy2)

        self.gridLayout_33.addWidget(self.label_19, 2, 0, 2, 1)


        self.gridLayout_35.addLayout(self.gridLayout_33, 1, 0, 1, 1)

        self.label_35 = QLabel(self.CreateNewPanels)
        self.label_35.setObjectName(u"label_35")

        self.gridLayout_35.addWidget(self.label_35, 0, 0, 1, 1)

        self.tabWidget.addTab(self.CreateNewPanels, "")
        self.CreateMacroButtons = QWidget()
        self.CreateMacroButtons.setObjectName(u"CreateMacroButtons")
        self.gridLayout_57 = QGridLayout(self.CreateMacroButtons)
        self.gridLayout_57.setObjectName(u"gridLayout_57")
        self.label_26 = QLabel(self.CreateMacroButtons)
        self.label_26.setObjectName(u"label_26")
        self.label_26.setWordWrap(True)

        self.gridLayout_57.addWidget(self.label_26, 0, 0, 1, 2)

        self.groupBox_7 = QGroupBox(self.CreateMacroButtons)
        self.groupBox_7.setObjectName(u"groupBox_7")
        self.gridLayout_25 = QGridLayout(self.groupBox_7)
        self.gridLayout_25.setObjectName(u"gridLayout_25")
        self.gridLayout_25.setContentsMargins(6, 6, 6, 6)
        self.MacroList = QListWidget(self.groupBox_7)
        self.MacroList.setObjectName(u"MacroList")
        sizePolicy8 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        sizePolicy8.setHorizontalStretch(0)
        sizePolicy8.setVerticalStretch(0)
        sizePolicy8.setHeightForWidth(self.MacroList.sizePolicy().hasHeightForWidth())
        self.MacroList.setSizePolicy(sizePolicy8)
        self.MacroList.setMaximumSize(QSize(16777215, 300))
        self.MacroList.setFrameShape(QFrame.Shape.Box)
        self.MacroList.setDragEnabled(True)
        self.MacroList.setDragDropMode(QAbstractItemView.DragDropMode.DragDrop)
        self.MacroList.setSupportedDragActions(Qt.DropAction.IgnoreAction)

        self.gridLayout_25.addWidget(self.MacroList, 0, 0, 1, 1)


        self.gridLayout_57.addWidget(self.groupBox_7, 1, 0, 1, 1)

        self.groupBox_6 = QGroupBox(self.CreateMacroButtons)
        self.groupBox_6.setObjectName(u"groupBox_6")
        self.gridLayout_54 = QGridLayout(self.groupBox_6)
        self.gridLayout_54.setObjectName(u"gridLayout_54")
        self.gridLayout_54.setContentsMargins(6, 6, 6, 6)
        self.gridLayout_55 = QGridLayout()
        self.gridLayout_55.setObjectName(u"gridLayout_55")
        self.gridLayout_55.setHorizontalSpacing(0)
        self.gridLayout_55.setVerticalSpacing(3)
        self.SetShortcut = QLineEdit(self.groupBox_6)
        self.SetShortcut.setObjectName(u"SetShortcut")
        sizePolicy7.setHeightForWidth(self.SetShortcut.sizePolicy().hasHeightForWidth())
        self.SetShortcut.setSizePolicy(sizePolicy7)
        self.SetShortcut.setMinimumSize(QSize(200, 30))
        self.SetShortcut.setMaximumSize(QSize(16777215, 30))
        self.SetShortcut.setInputMethodHints(Qt.InputMethodHint.ImhNone)
        self.SetShortcut.setEchoMode(QLineEdit.EchoMode.Normal)
        self.SetShortcut.setClearButtonEnabled(True)

        self.gridLayout_55.addWidget(self.SetShortcut, 5, 1, 1, 1)

        self.SetStatusText = QLineEdit(self.groupBox_6)
        self.SetStatusText.setObjectName(u"SetStatusText")
        sizePolicy7.setHeightForWidth(self.SetStatusText.sizePolicy().hasHeightForWidth())
        self.SetStatusText.setSizePolicy(sizePolicy7)
        self.SetStatusText.setMinimumSize(QSize(200, 30))
        self.SetStatusText.setMaximumSize(QSize(16777215, 30))

        self.gridLayout_55.addWidget(self.SetStatusText, 3, 1, 1, 1)

        self.SetMenuText = QLineEdit(self.groupBox_6)
        self.SetMenuText.setObjectName(u"SetMenuText")
        sizePolicy7.setHeightForWidth(self.SetMenuText.sizePolicy().hasHeightForWidth())
        self.SetMenuText.setSizePolicy(sizePolicy7)
        self.SetMenuText.setMinimumSize(QSize(200, 30))
        self.SetMenuText.setMaximumSize(QSize(16777215, 30))

        self.gridLayout_55.addWidget(self.SetMenuText, 1, 1, 1, 1)

        self.label_27 = QLabel(self.groupBox_6)
        self.label_27.setObjectName(u"label_27")
        sizePolicy2.setHeightForWidth(self.label_27.sizePolicy().hasHeightForWidth())
        self.label_27.setSizePolicy(sizePolicy2)
        self.label_27.setMinimumSize(QSize(100, 0))
        self.label_27.setBaseSize(QSize(0, 0))

        self.gridLayout_55.addWidget(self.label_27, 2, 0, 1, 1)

        self.label_28 = QLabel(self.groupBox_6)
        self.label_28.setObjectName(u"label_28")
        sizePolicy2.setHeightForWidth(self.label_28.sizePolicy().hasHeightForWidth())
        self.label_28.setSizePolicy(sizePolicy2)
        self.label_28.setMinimumSize(QSize(100, 0))
        self.label_28.setBaseSize(QSize(0, 0))

        self.gridLayout_55.addWidget(self.label_28, 0, 0, 1, 1)

        self.label_29 = QLabel(self.groupBox_6)
        self.label_29.setObjectName(u"label_29")
        sizePolicy2.setHeightForWidth(self.label_29.sizePolicy().hasHeightForWidth())
        self.label_29.setSizePolicy(sizePolicy2)
        self.label_29.setMinimumSize(QSize(100, 0))
        self.label_29.setBaseSize(QSize(0, 0))

        self.gridLayout_55.addWidget(self.label_29, 3, 0, 1, 1)

        self.label_30 = QLabel(self.groupBox_6)
        self.label_30.setObjectName(u"label_30")
        sizePolicy2.setHeightForWidth(self.label_30.sizePolicy().hasHeightForWidth())
        self.label_30.setSizePolicy(sizePolicy2)
        self.label_30.setMinimumSize(QSize(100, 0))
        self.label_30.setBaseSize(QSize(0, 0))

        self.gridLayout_55.addWidget(self.label_30, 5, 0, 1, 1)

        self.label_31 = QLabel(self.groupBox_6)
        self.label_31.setObjectName(u"label_31")
        sizePolicy2.setHeightForWidth(self.label_31.sizePolicy().hasHeightForWidth())
        self.label_31.setSizePolicy(sizePolicy2)
        self.label_31.setMinimumSize(QSize(100, 0))
        self.label_31.setBaseSize(QSize(0, 0))

        self.gridLayout_55.addWidget(self.label_31, 4, 0, 1, 1)

        self.SelectMacro = QComboBox(self.groupBox_6)
        self.SelectMacro.setObjectName(u"SelectMacro")
        sizePolicy7.setHeightForWidth(self.SelectMacro.sizePolicy().hasHeightForWidth())
        self.SelectMacro.setSizePolicy(sizePolicy7)
        self.SelectMacro.setMinimumSize(QSize(200, 30))
        self.SelectMacro.setMaximumSize(QSize(16777215, 30))
        self.SelectMacro.setBaseSize(QSize(0, 0))

        self.gridLayout_55.addWidget(self.SelectMacro, 0, 1, 1, 1)

        self.SetToolTip = QLineEdit(self.groupBox_6)
        self.SetToolTip.setObjectName(u"SetToolTip")
        sizePolicy7.setHeightForWidth(self.SetToolTip.sizePolicy().hasHeightForWidth())
        self.SetToolTip.setSizePolicy(sizePolicy7)
        self.SetToolTip.setMinimumSize(QSize(200, 30))
        self.SetToolTip.setMaximumSize(QSize(16777215, 30))

        self.gridLayout_55.addWidget(self.SetToolTip, 2, 1, 1, 1)

        self.label_32 = QLabel(self.groupBox_6)
        self.label_32.setObjectName(u"label_32")
        sizePolicy2.setHeightForWidth(self.label_32.sizePolicy().hasHeightForWidth())
        self.label_32.setSizePolicy(sizePolicy2)
        self.label_32.setMinimumSize(QSize(100, 0))
        self.label_32.setBaseSize(QSize(0, 0))

        self.gridLayout_55.addWidget(self.label_32, 1, 0, 1, 1)

        self.SetWhatIsThis = QLineEdit(self.groupBox_6)
        self.SetWhatIsThis.setObjectName(u"SetWhatIsThis")
        sizePolicy7.setHeightForWidth(self.SetWhatIsThis.sizePolicy().hasHeightForWidth())
        self.SetWhatIsThis.setSizePolicy(sizePolicy7)
        self.SetWhatIsThis.setMinimumSize(QSize(200, 30))
        self.SetWhatIsThis.setMaximumSize(QSize(16777215, 30))

        self.gridLayout_55.addWidget(self.SetWhatIsThis, 4, 1, 1, 1)

        self.SelectIcon = QToolButton(self.groupBox_6)
        self.SelectIcon.setObjectName(u"SelectIcon")
        self.SelectIcon.setMaximumSize(QSize(32, 32))

        self.gridLayout_55.addWidget(self.SelectIcon, 6, 1, 1, 1)

        self.label_33 = QLabel(self.groupBox_6)
        self.label_33.setObjectName(u"label_33")
        sizePolicy2.setHeightForWidth(self.label_33.sizePolicy().hasHeightForWidth())
        self.label_33.setSizePolicy(sizePolicy2)
        self.label_33.setMinimumSize(QSize(100, 0))
        self.label_33.setBaseSize(QSize(0, 0))

        self.gridLayout_55.addWidget(self.label_33, 6, 0, 1, 1)


        self.gridLayout_54.addLayout(self.gridLayout_55, 0, 0, 1, 1)

        self.verticalSpacer_24 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_54.addItem(self.verticalSpacer_24, 0, 1, 1, 1)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setSpacing(6)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.AddButton = QPushButton(self.groupBox_6)
        self.AddButton.setObjectName(u"AddButton")

        self.horizontalLayout.addWidget(self.AddButton)

        self.RemoveButton = QPushButton(self.groupBox_6)
        self.RemoveButton.setObjectName(u"RemoveButton")

        self.horizontalLayout.addWidget(self.RemoveButton)


        self.gridLayout_54.addLayout(self.horizontalLayout, 2, 0, 1, 1)


        self.gridLayout_57.addWidget(self.groupBox_6, 1, 1, 1, 1)

        self.groupBox_8 = QGroupBox(self.CreateMacroButtons)
        self.groupBox_8.setObjectName(u"groupBox_8")
        sizePolicy9 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        sizePolicy9.setHorizontalStretch(0)
        sizePolicy9.setVerticalStretch(0)
        sizePolicy9.setHeightForWidth(self.groupBox_8.sizePolicy().hasHeightForWidth())
        self.groupBox_8.setSizePolicy(sizePolicy9)
        self.gridLayout_56 = QGridLayout(self.groupBox_8)
        self.gridLayout_56.setObjectName(u"gridLayout_56")
        self.gridLayout_56.setContentsMargins(6, 6, 6, 6)
        self.ListMacroButtons = QTableWidget(self.groupBox_8)
        if (self.ListMacroButtons.columnCount() < 6):
            self.ListMacroButtons.setColumnCount(6)
        __qtablewidgetitem = QTableWidgetItem()
        self.ListMacroButtons.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.ListMacroButtons.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.ListMacroButtons.setHorizontalHeaderItem(2, __qtablewidgetitem2)
        __qtablewidgetitem3 = QTableWidgetItem()
        self.ListMacroButtons.setHorizontalHeaderItem(3, __qtablewidgetitem3)
        __qtablewidgetitem4 = QTableWidgetItem()
        self.ListMacroButtons.setHorizontalHeaderItem(4, __qtablewidgetitem4)
        if (self.ListMacroButtons.rowCount() < 6):
            self.ListMacroButtons.setRowCount(6)
        __qtablewidgetitem5 = QTableWidgetItem()
        self.ListMacroButtons.setVerticalHeaderItem(0, __qtablewidgetitem5)
        __qtablewidgetitem6 = QTableWidgetItem()
        self.ListMacroButtons.setVerticalHeaderItem(1, __qtablewidgetitem6)
        __qtablewidgetitem7 = QTableWidgetItem()
        self.ListMacroButtons.setVerticalHeaderItem(2, __qtablewidgetitem7)
        __qtablewidgetitem8 = QTableWidgetItem()
        self.ListMacroButtons.setVerticalHeaderItem(3, __qtablewidgetitem8)
        __qtablewidgetitem9 = QTableWidgetItem()
        self.ListMacroButtons.setVerticalHeaderItem(4, __qtablewidgetitem9)
        __qtablewidgetitem10 = QTableWidgetItem()
        self.ListMacroButtons.setVerticalHeaderItem(5, __qtablewidgetitem10)
        __qtablewidgetitem11 = QTableWidgetItem()
        __qtablewidgetitem11.setFlags(Qt.ItemIsSelectable|Qt.ItemIsEnabled)
        self.ListMacroButtons.setItem(0, 0, __qtablewidgetitem11)
        self.ListMacroButtons.setObjectName(u"ListMacroButtons")
        sizePolicy10 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sizePolicy10.setHorizontalStretch(0)
        sizePolicy10.setVerticalStretch(0)
        sizePolicy10.setHeightForWidth(self.ListMacroButtons.sizePolicy().hasHeightForWidth())
        self.ListMacroButtons.setSizePolicy(sizePolicy10)
        self.ListMacroButtons.setFrameShape(QFrame.Shape.Box)
        self.ListMacroButtons.setEditTriggers(QAbstractItemView.EditTrigger.AllEditTriggers)
        self.ListMacroButtons.setTabKeyNavigation(False)
        self.ListMacroButtons.setProperty(u"showDropIndicator", False)
        self.ListMacroButtons.setDragDropOverwriteMode(False)
        self.ListMacroButtons.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.ListMacroButtons.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.ListMacroButtons.setShowGrid(False)
        self.ListMacroButtons.setSupportedDragActions(Qt.DropAction.IgnoreAction)
        self.ListMacroButtons.horizontalHeader().setVisible(False)
        self.ListMacroButtons.horizontalHeader().setHighlightSections(False)
        self.ListMacroButtons.verticalHeader().setVisible(False)
        self.ListMacroButtons.verticalHeader().setHighlightSections(False)

        self.gridLayout_56.addWidget(self.ListMacroButtons, 0, 1, 1, 2)

        self.BrowseIcons = QPushButton(self.groupBox_8)
        self.BrowseIcons.setObjectName(u"BrowseIcons")

        self.gridLayout_56.addWidget(self.BrowseIcons, 1, 1, 1, 1)

        self.horizontalSpacer_5 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_56.addItem(self.horizontalSpacer_5, 1, 2, 1, 1)

        self.verticalSpacer_25 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_56.addItem(self.verticalSpacer_25, 2, 2, 1, 1)


        self.gridLayout_57.addWidget(self.groupBox_8, 2, 0, 1, 2)

        self.tabWidget.addTab(self.CreateMacroButtons, "")
        self.RibbonDesign = QWidget()
        self.RibbonDesign.setObjectName(u"RibbonDesign")
        sizePolicy3.setHeightForWidth(self.RibbonDesign.sizePolicy().hasHeightForWidth())
        self.RibbonDesign.setSizePolicy(sizePolicy3)
        self.RibbonDesign.setMinimumSize(QSize(900, 0))
        self.RibbonDesign.setSizeIncrement(QSize(10, 0))
        self.RibbonDesign.setBaseSize(QSize(900, 0))
        self.RibbonDesign.setAutoFillBackground(True)
        self.gridLayout_15 = QGridLayout(self.RibbonDesign)
        self.gridLayout_15.setObjectName(u"gridLayout_15")
        self.gridLayout_5 = QGridLayout()
        self.gridLayout_5.setObjectName(u"gridLayout_5")
        self.gridLayout_5.setContentsMargins(6, 6, 0, 6)
        self.label_2 = QLabel(self.RibbonDesign)
        self.label_2.setObjectName(u"label_2")

        self.gridLayout_5.addWidget(self.label_2, 1, 0, 1, 1)

        self.WorkbenchList_RD = QComboBox(self.RibbonDesign)
        self.WorkbenchList_RD.setObjectName(u"WorkbenchList_RD")
        sizePolicy11 = QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed)
        sizePolicy11.setHorizontalStretch(0)
        sizePolicy11.setVerticalStretch(0)
        sizePolicy11.setHeightForWidth(self.WorkbenchList_RD.sizePolicy().hasHeightForWidth())
        self.WorkbenchList_RD.setSizePolicy(sizePolicy11)
        self.WorkbenchList_RD.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_5.addWidget(self.WorkbenchList_RD, 0, 1, 1, 1)

        self.PanelList_RD = QComboBox(self.RibbonDesign)
        self.PanelList_RD.setObjectName(u"PanelList_RD")
        self.PanelList_RD.setInsertPolicy(QComboBox.InsertPolicy.InsertAlphabetically)

        self.gridLayout_5.addWidget(self.PanelList_RD, 1, 1, 1, 1)

        self.label = QLabel(self.RibbonDesign)
        self.label.setObjectName(u"label")

        self.gridLayout_5.addWidget(self.label, 0, 0, 1, 1)


        self.gridLayout_15.addLayout(self.gridLayout_5, 1, 0, 1, 1)

        self.gridLayout_19 = QGridLayout()
        self.gridLayout_19.setSpacing(0)
        self.gridLayout_19.setObjectName(u"gridLayout_19")
        self.gridLayout_19.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.frame2 = QFrame(self.RibbonDesign)
        self.frame2.setObjectName(u"frame2")
        sizePolicy3.setHeightForWidth(self.frame2.sizePolicy().hasHeightForWidth())
        self.frame2.setSizePolicy(sizePolicy3)
        self.frame2.setMinimumSize(QSize(350, 0))
        self.frame2.setBaseSize(QSize(350, 0))
        self.frame2.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame2.setFrameShadow(QFrame.Shadow.Plain)
        self.gridLayout_13 = QGridLayout(self.frame2)
        self.gridLayout_13.setObjectName(u"gridLayout_13")
        self.gridLayout_13.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.gridLayout_13.setVerticalSpacing(6)
        self.gridLayout_13.setContentsMargins(6, 6, 0, 6)
        self.label_4 = QLabel(self.frame2)
        self.label_4.setObjectName(u"label_4")
        font2 = QFont()
        font2.setBold(True)
        font2.setStyleStrategy(QFont.NoAntialias)
        self.label_4.setFont(font2)

        self.gridLayout_13.addWidget(self.label_4, 0, 0, 1, 1)

        self.IconOnly_RD = QCheckBox(self.frame2)
        self.IconOnly_RD.setObjectName(u"IconOnly_RD")
        self.IconOnly_RD.setMinimumSize(QSize(0, 34))

        self.gridLayout_13.addWidget(self.IconOnly_RD, 2, 0, 1, 1)

        self.PanelOrder_RD = QListWidget(self.frame2)
        __qlistwidgetitem12 = QListWidgetItem(self.PanelOrder_RD)
        __qlistwidgetitem12.setCheckState(Qt.Checked)
        self.PanelOrder_RD.setObjectName(u"PanelOrder_RD")
        sizePolicy1.setHeightForWidth(self.PanelOrder_RD.sizePolicy().hasHeightForWidth())
        self.PanelOrder_RD.setSizePolicy(sizePolicy1)
        self.PanelOrder_RD.setMinimumSize(QSize(300, 0))
        self.PanelOrder_RD.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.PanelOrder_RD.setMovement(QListView.Movement.Free)
        self.PanelOrder_RD.setSortingEnabled(False)

        self.gridLayout_13.addWidget(self.PanelOrder_RD, 1, 0, 1, 1)


        self.gridLayout_19.addWidget(self.frame2, 1, 0, 1, 1)


        self.gridLayout_15.addLayout(self.gridLayout_19, 2, 0, 1, 1)

        self.gridLayout_20 = QGridLayout()
        self.gridLayout_20.setObjectName(u"gridLayout_20")
        self.verticalSpacer_12 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_20.addItem(self.verticalSpacer_12, 0, 0, 1, 1)

        self.MoveUpPanel_RD = QToolButton(self.RibbonDesign)
        self.MoveUpPanel_RD.setObjectName(u"MoveUpPanel_RD")
        self.MoveUpPanel_RD.setText(u"...")
        self.MoveUpPanel_RD.setArrowType(Qt.ArrowType.UpArrow)

        self.gridLayout_20.addWidget(self.MoveUpPanel_RD, 1, 0, 1, 1)

        self.MoveDownPanel_RD = QToolButton(self.RibbonDesign)
        self.MoveDownPanel_RD.setObjectName(u"MoveDownPanel_RD")
        self.MoveDownPanel_RD.setText(u"...")
        self.MoveDownPanel_RD.setArrowType(Qt.ArrowType.DownArrow)

        self.gridLayout_20.addWidget(self.MoveDownPanel_RD, 2, 0, 1, 1)

        self.verticalSpacer_11 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_20.addItem(self.verticalSpacer_11, 3, 0, 1, 1)


        self.gridLayout_15.addLayout(self.gridLayout_20, 2, 1, 1, 1)

        self.gridLayout_16 = QGridLayout()
        self.gridLayout_16.setSpacing(0)
        self.gridLayout_16.setObjectName(u"gridLayout_16")
        self.gridLayout_16.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.gridLayout_16.setContentsMargins(0, 0, 0, 0)
        self.frame3 = QFrame(self.RibbonDesign)
        self.frame3.setObjectName(u"frame3")
        sizePolicy3.setHeightForWidth(self.frame3.sizePolicy().hasHeightForWidth())
        self.frame3.setSizePolicy(sizePolicy3)
        self.frame3.setMinimumSize(QSize(506, 0))
        self.frame3.setFrameShape(QFrame.Shape.StyledPanel)
        self.gridLayout_14 = QGridLayout(self.frame3)
        self.gridLayout_14.setSpacing(6)
        self.gridLayout_14.setObjectName(u"gridLayout_14")
        self.gridLayout_14.setContentsMargins(6, 6, 6, 6)
        self.horizontalSpacer_4 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_14.addItem(self.horizontalSpacer_4, 2, 0, 1, 1)

        self.label_12 = QLabel(self.frame3)
        self.label_12.setObjectName(u"label_12")
        self.label_12.setFont(font2)

        self.gridLayout_14.addWidget(self.label_12, 0, 0, 1, 5)

        self.AddSeparator_RD = QPushButton(self.frame3)
        self.AddSeparator_RD.setObjectName(u"AddSeparator_RD")
        self.AddSeparator_RD.setMinimumSize(QSize(100, 0))
        self.AddSeparator_RD.setFont(font1)

        self.gridLayout_14.addWidget(self.AddSeparator_RD, 2, 1, 1, 1)

        self.RemoveSeparator_RD = QPushButton(self.frame3)
        self.RemoveSeparator_RD.setObjectName(u"RemoveSeparator_RD")
        self.RemoveSeparator_RD.setMinimumSize(QSize(100, 0))
        self.RemoveSeparator_RD.setFont(font1)

        self.gridLayout_14.addWidget(self.RemoveSeparator_RD, 2, 2, 1, 1)

        self.horizontalSpacer_12 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_14.addItem(self.horizontalSpacer_12, 2, 3, 1, 1)

        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalSpacer_9 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout.addItem(self.verticalSpacer_9)

        self.MoveUp_RibbonCommand_RD = QToolButton(self.frame3)
        self.MoveUp_RibbonCommand_RD.setObjectName(u"MoveUp_RibbonCommand_RD")
        self.MoveUp_RibbonCommand_RD.setText(u"...")
        self.MoveUp_RibbonCommand_RD.setArrowType(Qt.ArrowType.UpArrow)

        self.verticalLayout.addWidget(self.MoveUp_RibbonCommand_RD)

        self.MoveDown_RibbonCommand_RD = QToolButton(self.frame3)
        self.MoveDown_RibbonCommand_RD.setObjectName(u"MoveDown_RibbonCommand_RD")
        self.MoveDown_RibbonCommand_RD.setText(u"...")
        self.MoveDown_RibbonCommand_RD.setArrowType(Qt.ArrowType.DownArrow)

        self.verticalLayout.addWidget(self.MoveDown_RibbonCommand_RD)

        self.verticalSpacer_8 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout.addItem(self.verticalSpacer_8)


        self.gridLayout_14.addLayout(self.verticalLayout, 1, 4, 1, 1)

        self.CommandTable_RD = QTableWidget(self.frame3)
        if (self.CommandTable_RD.columnCount() < 5):
            self.CommandTable_RD.setColumnCount(5)
        __qtablewidgetitem12 = QTableWidgetItem()
        self.CommandTable_RD.setHorizontalHeaderItem(0, __qtablewidgetitem12)
        __qtablewidgetitem13 = QTableWidgetItem()
        self.CommandTable_RD.setHorizontalHeaderItem(1, __qtablewidgetitem13)
        __qtablewidgetitem14 = QTableWidgetItem()
        self.CommandTable_RD.setHorizontalHeaderItem(2, __qtablewidgetitem14)
        __qtablewidgetitem15 = QTableWidgetItem()
        self.CommandTable_RD.setHorizontalHeaderItem(3, __qtablewidgetitem15)
        __qtablewidgetitem16 = QTableWidgetItem()
        self.CommandTable_RD.setHorizontalHeaderItem(4, __qtablewidgetitem16)
        if (self.CommandTable_RD.rowCount() < 1):
            self.CommandTable_RD.setRowCount(1)
        __qtablewidgetitem17 = QTableWidgetItem()
        __qtablewidgetitem17.setFlags(Qt.ItemIsSelectable|Qt.ItemIsEnabled)
        self.CommandTable_RD.setItem(0, 0, __qtablewidgetitem17)
        brush = QBrush(QColor(0, 0, 0, 255))
        brush.setStyle(Qt.BrushStyle.NoBrush)
        __qtablewidgetitem18 = QTableWidgetItem()
        __qtablewidgetitem18.setCheckState(Qt.Checked)
        __qtablewidgetitem18.setTextAlignment(Qt.AlignCenter)
        __qtablewidgetitem18.setBackground(brush)
        __qtablewidgetitem18.setFlags(Qt.ItemIsSelectable|Qt.ItemIsUserCheckable|Qt.ItemIsEnabled)
        self.CommandTable_RD.setItem(0, 1, __qtablewidgetitem18)
        __qtablewidgetitem19 = QTableWidgetItem()
        __qtablewidgetitem19.setCheckState(Qt.Checked)
        __qtablewidgetitem19.setTextAlignment(Qt.AlignCenter)
        __qtablewidgetitem19.setFlags(Qt.ItemIsSelectable|Qt.ItemIsUserCheckable|Qt.ItemIsEnabled)
        self.CommandTable_RD.setItem(0, 2, __qtablewidgetitem19)
        __qtablewidgetitem20 = QTableWidgetItem()
        __qtablewidgetitem20.setCheckState(Qt.Checked)
        __qtablewidgetitem20.setTextAlignment(Qt.AlignCenter)
        __qtablewidgetitem20.setFlags(Qt.ItemIsSelectable|Qt.ItemIsUserCheckable|Qt.ItemIsEnabled)
        self.CommandTable_RD.setItem(0, 3, __qtablewidgetitem20)
        __qtablewidgetitem21 = QTableWidgetItem()
        __qtablewidgetitem21.setCheckState(Qt.Checked)
        self.CommandTable_RD.setItem(0, 4, __qtablewidgetitem21)
        self.CommandTable_RD.setObjectName(u"CommandTable_RD")
        sizePolicy3.setHeightForWidth(self.CommandTable_RD.sizePolicy().hasHeightForWidth())
        self.CommandTable_RD.setSizePolicy(sizePolicy3)
        self.CommandTable_RD.setMinimumSize(QSize(470, 300))
        self.CommandTable_RD.setSizeIncrement(QSize(5, 5))
        self.CommandTable_RD.setBaseSize(QSize(300, 500))
        self.CommandTable_RD.setStyleSheet(u"border-color: rgb(167, 167rgb(217, 217, 217), 167);")
        self.CommandTable_RD.setFrameShape(QFrame.Shape.StyledPanel)
        self.CommandTable_RD.setFrameShadow(QFrame.Shadow.Sunken)
        self.CommandTable_RD.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        self.CommandTable_RD.setAlternatingRowColors(True)
        self.CommandTable_RD.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.CommandTable_RD.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)
        self.CommandTable_RD.setIconSize(QSize(16, 16))
        self.CommandTable_RD.horizontalHeader().setVisible(False)
        self.CommandTable_RD.horizontalHeader().setCascadingSectionResizes(False)
        self.CommandTable_RD.horizontalHeader().setProperty(u"showSortIndicator", False)
        self.CommandTable_RD.verticalHeader().setVisible(False)

        self.gridLayout_14.addWidget(self.CommandTable_RD, 1, 0, 1, 4)


        self.gridLayout_16.addWidget(self.frame3, 1, 0, 1, 5)


        self.gridLayout_15.addLayout(self.gridLayout_16, 2, 2, 1, 1)

        self.label_36 = QLabel(self.RibbonDesign)
        self.label_36.setObjectName(u"label_36")

        self.gridLayout_15.addWidget(self.label_36, 0, 0, 1, 3)

        self.tabWidget.addTab(self.RibbonDesign, "")

        self.gridLayout_26.addWidget(self.tabWidget, 0, 0, 1, 1)

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        self.gridLayout_6.addWidget(self.scrollArea, 1, 0, 1, 13)

        self.horizontalSpacer_3 = QSpacerItem(10, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.gridLayout_6.addItem(self.horizontalSpacer_3, 3, 11, 1, 1)

        self.ResetJson = QPushButton(Form)
        self.ResetJson.setObjectName(u"ResetJson")
        self.ResetJson.setEnabled(True)

        self.gridLayout_6.addWidget(self.ResetJson, 3, 0, 1, 1)

        self.HelpButton = QToolButton(Form)
        self.HelpButton.setObjectName(u"HelpButton")
        self.HelpButton.setText(u"...")

        self.gridLayout_6.addWidget(self.HelpButton, 3, 12, 1, 1)

        self.Cancel = QPushButton(Form)
        self.Cancel.setObjectName(u"Cancel")

        self.gridLayout_6.addWidget(self.Cancel, 3, 9, 1, 1)

        self.gridLayout_28 = QGridLayout()
        self.gridLayout_28.setObjectName(u"gridLayout_28")
        self.gridLayout_28.setVerticalSpacing(0)
        self.label_14 = QLabel(Form)
        self.label_14.setObjectName(u"label_14")
        sizePolicy3.setHeightForWidth(self.label_14.sizePolicy().hasHeightForWidth())
        self.label_14.setSizePolicy(sizePolicy3)

        self.gridLayout_28.addWidget(self.label_14, 0, 2, 1, 1)

        self.LoadWB = QPushButton(Form)
        self.LoadWB.setObjectName(u"LoadWB")
        sizePolicy5.setHeightForWidth(self.LoadWB.sizePolicy().hasHeightForWidth())
        self.LoadWB.setSizePolicy(sizePolicy5)
        self.LoadWB.setMinimumSize(QSize(10, 10))
        icon = QIcon(QIcon.fromTheme(QIcon.ThemeIcon.ViewRefresh))
        self.LoadWB.setIcon(icon)

        self.gridLayout_28.addWidget(self.LoadWB, 0, 0, 2, 1)

        self.TimeStamp_Reloaded = QLabel(Form)
        self.TimeStamp_Reloaded.setObjectName(u"TimeStamp_Reloaded")
        font3 = QFont()
        font3.setPointSize(7)
        font3.setItalic(True)
        self.TimeStamp_Reloaded.setFont(font3)

        self.gridLayout_28.addWidget(self.TimeStamp_Reloaded, 1, 2, 1, 1)


        self.gridLayout_6.addLayout(self.gridLayout_28, 2, 0, 1, 13)

        self.RestoreJson = QPushButton(Form)
        self.RestoreJson.setObjectName(u"RestoreJson")
        self.RestoreJson.setEnabled(True)

        self.gridLayout_6.addWidget(self.RestoreJson, 3, 2, 1, 1)

        self.horizontalSpacer = QSpacerItem(10, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.gridLayout_6.addItem(self.horizontalSpacer, 3, 1, 1, 1)

        self.Close = QPushButton(Form)
        self.Close.setObjectName(u"Close")

        self.gridLayout_6.addWidget(self.Close, 3, 7, 1, 1)

        self.SaveCurrentLayout = QPushButton(Form)
        self.SaveCurrentLayout.setObjectName(u"SaveCurrentLayout")

        self.gridLayout_6.addWidget(self.SaveCurrentLayout, 3, 6, 1, 1)


        self.gridLayout_53.addLayout(self.gridLayout_6, 1, 0, 1, 1)


        self.retranslateUi(Form)

        self.tabWidget.setCurrentIndex(3)


        QMetaObject.connectSlotsByName(Form)
    # setupUi

    def retranslateUi(self, Form):
        Form.setWindowTitle(QCoreApplication.translate("Form", u"Ribbon design", None))
        self.Cancel_2.setText(QCoreApplication.translate("Form", u"Cancel", None))
#if QT_CONFIG(shortcut)
        self.Cancel_2.setShortcut(QCoreApplication.translate("Form", u"Esc", None))
#endif // QT_CONFIG(shortcut)
        self.UpdateJson_2.setText(QCoreApplication.translate("Form", u"Save", None))
        self.Close_2.setText(QCoreApplication.translate("Form", u"Save and restart", None))
        self.SaveCurrentLayout_2.setText(QCoreApplication.translate("Form", u"Save current layout and restart", None))
        self.UpdateJson.setText(QCoreApplication.translate("Form", u"Save", None))
        self.SetupBox.setTitle(QCoreApplication.translate("Form", u"Set inital button size - Workbenches", None))
        self.label_15.setText(QCoreApplication.translate("Form", u"Set all buttons to: ", None))
        self.DefaultButtonSize_IS_Workbenches.setItemText(0, QCoreApplication.translate("Form", u"Small", None))
        self.DefaultButtonSize_IS_Workbenches.setItemText(1, QCoreApplication.translate("Form", u"Medium", None))
        self.DefaultButtonSize_IS_Workbenches.setItemText(2, QCoreApplication.translate("Form", u"Large", None))

        self.label_16.setText(QCoreApplication.translate("Form", u"for:", None))

        __sortingEnabled = self.WorkbenchList_IS.isSortingEnabled()
        self.WorkbenchList_IS.setSortingEnabled(False)
        ___qlistwidgetitem = self.WorkbenchList_IS.item(0)
        ___qlistwidgetitem.setText(QCoreApplication.translate("Form", u"All", None))
        self.WorkbenchList_IS.setSortingEnabled(__sortingEnabled)

        self.GenerateSetup_IS_WorkBenches.setText(QCoreApplication.translate("Form", u"Generate", None))
        self.groupBox_2.setTitle(QCoreApplication.translate("Form", u"Set inital button size - Panels", None))
        self.label_24.setText(QCoreApplication.translate("Form", u"Set all buttons to: ", None))
        self.DefaultButtonSize_IS_Panels.setItemText(0, QCoreApplication.translate("Form", u"Small", None))
        self.DefaultButtonSize_IS_Panels.setItemText(1, QCoreApplication.translate("Form", u"Medium", None))
        self.DefaultButtonSize_IS_Panels.setItemText(2, QCoreApplication.translate("Form", u"Large", None))

        self.label_25.setText(QCoreApplication.translate("Form", u"for:", None))
        self.GenerateSetup_IS_Panels.setText(QCoreApplication.translate("Form", u"Generate", None))
        self.ExportBox.setTitle(QCoreApplication.translate("Form", u"Import/Export", None))
        self.groupBox_3.setTitle(QCoreApplication.translate("Form", u"Import workbench layout", None))
        self.ImportWorkbench_IS.setText(QCoreApplication.translate("Form", u"Import workbench", None))
        self.Importlayout_IS.setText(QCoreApplication.translate("Form", u"Import layout", None))
        self.ExportLayout_IS.setText(QCoreApplication.translate("Form", u"Export layout", None))
        self.ImportDropDownButtons_IS.setText(QCoreApplication.translate("Form", u"Import dropdown buttons", None))
        self.ImportCustomPanels_IS.setText(QCoreApplication.translate("Form", u"Import custom panels", None))
        self.groupBox_4.setTitle(QCoreApplication.translate("Form", u"Default custom panel position", None))
        self.CustomPanelPositionLeft.setText(QCoreApplication.translate("Form", u"Position custom panels left", None))
        self.CustomPanelPositionRight.setText(QCoreApplication.translate("Form", u"Position custom panels right", None))
        self.label_37.setText(QCoreApplication.translate("Form", u"Set the inital settings for the ribbon layout.\n"
"", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.InItialSetup), QCoreApplication.translate("Form", u"Initial setup", None))
#if QT_CONFIG(tooltip)
        self.MoveUp_Command_QC.setToolTip(QCoreApplication.translate("Form", u"Move up", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.MoveDown_Command_QC.setToolTip(QCoreApplication.translate("Form", u"Move down", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.Remove_Command_QC.setToolTip(QCoreApplication.translate("Form", u"Remove command", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.Add_Command_QC.setToolTip(QCoreApplication.translate("Form", u"Add command", None))
#endif // QT_CONFIG(tooltip)
        self.label_3.setText(QCoreApplication.translate("Form", u"Category:", None))
        self.SearchBar_QC.setInputMask("")
        self.SearchBar_QC.setText("")
        self.SearchBar_QC.setPlaceholderText(QCoreApplication.translate("Form", u"Type to search...", None))
        self.label_5.setText(QCoreApplication.translate("Form", u"Select commands to add to the quick access toolbar", None))

        __sortingEnabled1 = self.CommandsAvailable_QC.isSortingEnabled()
        self.CommandsAvailable_QC.setSortingEnabled(False)
        ___qlistwidgetitem1 = self.CommandsAvailable_QC.item(0)
        ___qlistwidgetitem1.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.CommandsAvailable_QC.setSortingEnabled(__sortingEnabled1)


        __sortingEnabled2 = self.CommandsSelected_QC.isSortingEnabled()
        self.CommandsSelected_QC.setSortingEnabled(False)
        ___qlistwidgetitem2 = self.CommandsSelected_QC.item(0)
        ___qlistwidgetitem2.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.CommandsSelected_QC.setSortingEnabled(__sortingEnabled2)

        self.RemoveSeparator_QC.setText(QCoreApplication.translate("Form", u"Remove separator", None))
        self.AddSeparator_QC.setText(QCoreApplication.translate("Form", u"Add separator", None))
        self.label_38.setText(QCoreApplication.translate("Form", u"Add commands to the Quick Access Toolbar or remove commands from the Quick Access Toolbar.\n"
"", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.QAToolbars), QCoreApplication.translate("Form", u"Quick access toolbar", None))

        __sortingEnabled3 = self.PanelsToExclude_EP.isSortingEnabled()
        self.PanelsToExclude_EP.setSortingEnabled(False)
        ___qlistwidgetitem3 = self.PanelsToExclude_EP.item(0)
        ___qlistwidgetitem3.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.PanelsToExclude_EP.setSortingEnabled(__sortingEnabled3)

#if QT_CONFIG(tooltip)
        self.RemovePanel_EP.setToolTip(QCoreApplication.translate("Form", u"Include panel", None))
#endif // QT_CONFIG(tooltip)
        self.RemovePanel_EP.setText(QCoreApplication.translate("Form", u"...", None))
#if QT_CONFIG(tooltip)
        self.AddPanel_EP.setToolTip(QCoreApplication.translate("Form", u"Exclude panel", None))
#endif // QT_CONFIG(tooltip)
        self.AddPanel_EP.setText(QCoreApplication.translate("Form", u"...", None))
        self.label_13.setText(QCoreApplication.translate("Form", u"<html><head/><body><p>Select panels to <span style=\" font-weight:600;\">exclude</span> from the ribbon.</p></body></html>", None))

        __sortingEnabled4 = self.PanelsExcluded_EP.isSortingEnabled()
        self.PanelsExcluded_EP.setSortingEnabled(False)
        ___qlistwidgetitem4 = self.PanelsExcluded_EP.item(0)
        ___qlistwidgetitem4.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.PanelsExcluded_EP.setSortingEnabled(__sortingEnabled4)

        self.label_8.setText(QCoreApplication.translate("Form", u"Category:", None))
        self.SearchBar_EP.setInputMask("")
        self.SearchBar_EP.setText("")
        self.SearchBar_EP.setPlaceholderText(QCoreApplication.translate("Form", u"Type to search...", None))
        self.label_39.setText(QCoreApplication.translate("Form", u"Exclude panels from showing on the ribbon.\n"
"", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.Toolbars), QCoreApplication.translate("Form", u"Exclude panels", None))

        __sortingEnabled5 = self.WorkbenchesAvailable_IW.isSortingEnabled()
        self.WorkbenchesAvailable_IW.setSortingEnabled(False)
        ___qlistwidgetitem5 = self.WorkbenchesAvailable_IW.item(0)
        ___qlistwidgetitem5.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.WorkbenchesAvailable_IW.setSortingEnabled(__sortingEnabled5)

        self.label_6.setText(QCoreApplication.translate("Form", u"<html><head/><body><p>Select workbenches to<span style=\" font-weight:600;\"> include</span> in the ribbon.</p></body></html>", None))

        __sortingEnabled6 = self.WorkbenchesSelected_IW.isSortingEnabled()
        self.WorkbenchesSelected_IW.setSortingEnabled(False)
        ___qlistwidgetitem6 = self.WorkbenchesSelected_IW.item(0)
        ___qlistwidgetitem6.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.WorkbenchesSelected_IW.setSortingEnabled(__sortingEnabled6)

#if QT_CONFIG(tooltip)
        self.RemoveWorkbench_IW.setToolTip(QCoreApplication.translate("Form", u"Exclude workbench", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.AddWorkbench_IW.setToolTip(QCoreApplication.translate("Form", u"Include workbench", None))
#endif // QT_CONFIG(tooltip)
        self.MoveUpWorkbench_IW.setText(QCoreApplication.translate("Form", u"...", None))
        self.MoveDownWorkbench_IW.setText(QCoreApplication.translate("Form", u"...", None))
        self.label_40.setText(QCoreApplication.translate("Form", u"Exclude workbenches. This will disable the workbenches and their buttons wont be available.\n"
"", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.Workbenches), QCoreApplication.translate("Form", u"Include workbenches", None))
        self.label_9.setText(QCoreApplication.translate("Form", u"Select custom panel:", None))
        self.RemovePanel_CP.setText(QCoreApplication.translate("Form", u"Remove panel", None))
        self.label_7.setText(QCoreApplication.translate("Form", u"Select workbench:", None))
        self.label_10.setText(QCoreApplication.translate("Form", u"Panel name", None))
        self.PanelName_CP.setPlaceholderText(QCoreApplication.translate("Form", u"Enter the name of your custom panel...", None))
        self.label_11.setText(QCoreApplication.translate("Form", u"<html><head/><body><p>Select panels to add to the custom panel.</p></body></html>", None))

        __sortingEnabled7 = self.PanelAvailable_CP.isSortingEnabled()
        self.PanelAvailable_CP.setSortingEnabled(False)
        ___qlistwidgetitem7 = self.PanelAvailable_CP.item(0)
        ___qlistwidgetitem7.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.PanelAvailable_CP.setSortingEnabled(__sortingEnabled7)


        __sortingEnabled8 = self.PanelSelected_CP.isSortingEnabled()
        self.PanelSelected_CP.setSortingEnabled(False)
        ___qlistwidgetitem8 = self.PanelSelected_CP.item(0)
        ___qlistwidgetitem8.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.PanelSelected_CP.setSortingEnabled(__sortingEnabled8)

        self.AddCustomPanel_CP.setText(QCoreApplication.translate("Form", u"Create/update panel", None))
#if QT_CONFIG(tooltip)
        self.MoveUpPanelCommand_CP.setToolTip(QCoreApplication.translate("Form", u"Move up", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.AddPanel_CP.setToolTip(QCoreApplication.translate("Form", u"Add panel buttons", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.MoveDownPanelCommand_CP.setToolTip(QCoreApplication.translate("Form", u"Move down", None))
#endif // QT_CONFIG(tooltip)
        self.label_34.setText(QCoreApplication.translate("Form", u"Combine two or more panels into one panel.\n"
"", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.CombineToolbars), QCoreApplication.translate("Form", u"Combine panels", None))
        self.groupBox_5.setTitle("")
        self.SearchBar_DDB.setInputMask("")
        self.SearchBar_DDB.setText("")
        self.SearchBar_DDB.setPlaceholderText(QCoreApplication.translate("Form", u"Type to search...", None))

        __sortingEnabled9 = self.CommandsAvailable_DDB.isSortingEnabled()
        self.CommandsAvailable_DDB.setSortingEnabled(False)
        ___qlistwidgetitem9 = self.CommandsAvailable_DDB.item(0)
        ___qlistwidgetitem9.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.CommandsAvailable_DDB.setSortingEnabled(__sortingEnabled9)

        self.label_22.setText(QCoreApplication.translate("Form", u"Category:", None))
#if QT_CONFIG(tooltip)
        self.MoveUpCommand_DDB.setToolTip(QCoreApplication.translate("Form", u"Move up", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.RemoveCommand_DDB.setToolTip(QCoreApplication.translate("Form", u"Remove command", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.MoveDownCommand_DDB.setToolTip(QCoreApplication.translate("Form", u"Move down", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.AddCommand_DDB.setToolTip(QCoreApplication.translate("Form", u"Add command", None))
#endif // QT_CONFIG(tooltip)
        self.RemoveControl_DDB.setText(QCoreApplication.translate("Form", u"Remove control", None))

        __sortingEnabled10 = self.NewControl_DDB.isSortingEnabled()
        self.NewControl_DDB.setSortingEnabled(False)
        ___qlistwidgetitem10 = self.NewControl_DDB.item(0)
        ___qlistwidgetitem10.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.NewControl_DDB.setSortingEnabled(__sortingEnabled10)

        self.CreateControl_DDB.setText(QCoreApplication.translate("Form", u"Create/update dropdown button", None))
        self.ControlName_DDB.setInputMask("")
        self.ControlName_DDB.setText("")
        self.ControlName_DDB.setPlaceholderText(QCoreApplication.translate("Form", u"Enter command name...", None))
        self.label_23.setText(QCoreApplication.translate("Form", u"Select commands to add to the new dropdown button. Drop down buttons can be added to the Ribbon or Quick Access Toolbar\n"
"", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.DropDownButtons), QCoreApplication.translate("Form", u"Create dropdown buttons", None))
        self.groupBox.setTitle("")
#if QT_CONFIG(tooltip)
        self.MoveDownPanelCommand_NP.setToolTip(QCoreApplication.translate("Form", u"Move down", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.MoveUpPanelCommand_NP.setToolTip(QCoreApplication.translate("Form", u"Move up", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.RemovePanelCommand_NP.setToolTip(QCoreApplication.translate("Form", u"Remove command", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.AddPanelCommand_NP.setToolTip(QCoreApplication.translate("Form", u"Add command", None))
#endif // QT_CONFIG(tooltip)
        self.label_20.setText(QCoreApplication.translate("Form", u"Select commands to add to the new panel", None))
        self.SearchBar_NP.setInputMask("")
        self.SearchBar_NP.setText("")
        self.SearchBar_NP.setPlaceholderText(QCoreApplication.translate("Form", u"Type to search...", None))

        __sortingEnabled11 = self.CommandsAvailable_NP.isSortingEnabled()
        self.CommandsAvailable_NP.setSortingEnabled(False)
        ___qlistwidgetitem11 = self.CommandsAvailable_NP.item(0)
        ___qlistwidgetitem11.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.CommandsAvailable_NP.setSortingEnabled(__sortingEnabled11)

        self.label_21.setText(QCoreApplication.translate("Form", u"Category:", None))

        __sortingEnabled12 = self.NewPanel_NP.isSortingEnabled()
        self.NewPanel_NP.setSortingEnabled(False)
        ___qlistwidgetitem12 = self.NewPanel_NP.item(0)
        ___qlistwidgetitem12.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.NewPanel_NP.setSortingEnabled(__sortingEnabled12)

        self.AddCustomToolbar_NP.setText(QCoreApplication.translate("Form", u"Create/update panel", None))
        self.PanelName_NP.setPlaceholderText(QCoreApplication.translate("Form", u"Enter the name of your custom panel...", None))
        self.label_17.setText(QCoreApplication.translate("Form", u"Select workbench:", None))
        self.label_18.setText(QCoreApplication.translate("Form", u"Select custom panel:", None))
        self.RemovePanel_NP.setText(QCoreApplication.translate("Form", u"Remove panel", None))
        self.label_19.setText(QCoreApplication.translate("Form", u"Panel name", None))
        self.label_35.setText(QCoreApplication.translate("Form", u"Create a new panel. Add any button from the list.\n"
"", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.CreateNewPanels), QCoreApplication.translate("Form", u"Create new panels", None))
        self.label_26.setText(QCoreApplication.translate("Form", u"Create macro buttons from macros. Macro buttons  can be added to the Ribbon or Quick Access Toolbar.\n"
"", None))
        self.groupBox_7.setTitle(QCoreApplication.translate("Form", u"Macro buttons:", None))
        self.groupBox_6.setTitle(QCoreApplication.translate("Form", u"Create macro button", None))
        self.label_27.setText(QCoreApplication.translate("Form", u"Tooltip", None))
        self.label_28.setText(QCoreApplication.translate("Form", u"Macro", None))
        self.label_29.setText(QCoreApplication.translate("Form", u"Status text", None))
        self.label_30.setText(QCoreApplication.translate("Form", u"Accelerator", None))
        self.label_31.setText(QCoreApplication.translate("Form", u"What's this", None))
        self.label_32.setText(QCoreApplication.translate("Form", u"Menu text", None))
        self.SelectIcon.setText(QCoreApplication.translate("Form", u"...", None))
        self.label_33.setText(QCoreApplication.translate("Form", u"Icon", None))
        self.AddButton.setText(QCoreApplication.translate("Form", u"Create/update macro button", None))
        self.RemoveButton.setText(QCoreApplication.translate("Form", u"Remove macro button", None))
        self.groupBox_8.setTitle(QCoreApplication.translate("Form", u"Available icons", None))
        ___qtablewidgetitem = self.ListMacroButtons.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("Form", u"New Column", None))
        ___qtablewidgetitem1 = self.ListMacroButtons.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("Form", u"1", None))
        ___qtablewidgetitem2 = self.ListMacroButtons.horizontalHeaderItem(2)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("Form", u"2", None))
        ___qtablewidgetitem3 = self.ListMacroButtons.horizontalHeaderItem(3)
        ___qtablewidgetitem3.setText(QCoreApplication.translate("Form", u"3", None))
        ___qtablewidgetitem4 = self.ListMacroButtons.horizontalHeaderItem(4)
        ___qtablewidgetitem4.setText(QCoreApplication.translate("Form", u"4", None))
        ___qtablewidgetitem5 = self.ListMacroButtons.verticalHeaderItem(0)
        ___qtablewidgetitem5.setText(QCoreApplication.translate("Form", u"New Row", None))
        ___qtablewidgetitem6 = self.ListMacroButtons.verticalHeaderItem(1)
        ___qtablewidgetitem6.setText(QCoreApplication.translate("Form", u"1", None))
        ___qtablewidgetitem7 = self.ListMacroButtons.verticalHeaderItem(2)
        ___qtablewidgetitem7.setText(QCoreApplication.translate("Form", u"2", None))
        ___qtablewidgetitem8 = self.ListMacroButtons.verticalHeaderItem(3)
        ___qtablewidgetitem8.setText(QCoreApplication.translate("Form", u"3", None))
        ___qtablewidgetitem9 = self.ListMacroButtons.verticalHeaderItem(4)
        ___qtablewidgetitem9.setText(QCoreApplication.translate("Form", u"4", None))
        ___qtablewidgetitem10 = self.ListMacroButtons.verticalHeaderItem(5)
        ___qtablewidgetitem10.setText(QCoreApplication.translate("Form", u"5", None))

        __sortingEnabled13 = self.ListMacroButtons.isSortingEnabled()
        self.ListMacroButtons.setSortingEnabled(False)
        self.ListMacroButtons.setSortingEnabled(__sortingEnabled13)

        self.BrowseIcons.setText(QCoreApplication.translate("Form", u"Browse for icons...", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.CreateMacroButtons), QCoreApplication.translate("Form", u"Create macro buttons", None))
        self.label_2.setText(QCoreApplication.translate("Form", u"Select panel:", None))
        self.label.setText(QCoreApplication.translate("Form", u"Select workbench:", None))
        self.label_4.setText(QCoreApplication.translate("Form", u"Set the panel order", None))
        self.IconOnly_RD.setText(QCoreApplication.translate("Form", u"Icon only", None))

        __sortingEnabled14 = self.PanelOrder_RD.isSortingEnabled()
        self.PanelOrder_RD.setSortingEnabled(False)
        ___qlistwidgetitem13 = self.PanelOrder_RD.item(0)
        ___qlistwidgetitem13.setText(QCoreApplication.translate("Form", u"New Item", None))
        self.PanelOrder_RD.setSortingEnabled(__sortingEnabled14)

#if QT_CONFIG(tooltip)
        self.MoveUpPanel_RD.setToolTip(QCoreApplication.translate("Form", u"Move up", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.MoveDownPanel_RD.setToolTip(QCoreApplication.translate("Form", u"Move down", None))
#endif // QT_CONFIG(tooltip)
        self.label_12.setText(QCoreApplication.translate("Form", u"Set the icon size", None))
        self.AddSeparator_RD.setText(QCoreApplication.translate("Form", u"Add separator", None))
        self.RemoveSeparator_RD.setText(QCoreApplication.translate("Form", u"Remove separator", None))
#if QT_CONFIG(tooltip)
        self.MoveUp_RibbonCommand_RD.setToolTip(QCoreApplication.translate("Form", u"Move up", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.MoveDown_RibbonCommand_RD.setToolTip(QCoreApplication.translate("Form", u"Move down", None))
#endif // QT_CONFIG(tooltip)
        ___qtablewidgetitem11 = self.CommandTable_RD.horizontalHeaderItem(0)
        ___qtablewidgetitem11.setText(QCoreApplication.translate("Form", u"Command", None))
        ___qtablewidgetitem12 = self.CommandTable_RD.horizontalHeaderItem(1)
        ___qtablewidgetitem12.setText(QCoreApplication.translate("Form", u"Small", None))
        ___qtablewidgetitem13 = self.CommandTable_RD.horizontalHeaderItem(2)
        ___qtablewidgetitem13.setText(QCoreApplication.translate("Form", u"Medium", None))
        ___qtablewidgetitem14 = self.CommandTable_RD.horizontalHeaderItem(3)
        ___qtablewidgetitem14.setText(QCoreApplication.translate("Form", u"Large", None))
        ___qtablewidgetitem15 = self.CommandTable_RD.horizontalHeaderItem(4)
        ___qtablewidgetitem15.setText(QCoreApplication.translate("Form", u"Enabled", None))

        __sortingEnabled15 = self.CommandTable_RD.isSortingEnabled()
        self.CommandTable_RD.setSortingEnabled(False)
        ___qtablewidgetitem16 = self.CommandTable_RD.item(0, 0)
        ___qtablewidgetitem16.setText(QCoreApplication.translate("Form", u"All", None))
        ___qtablewidgetitem17 = self.CommandTable_RD.item(0, 4)
        ___qtablewidgetitem17.setText(QCoreApplication.translate("Form", u"Enabled", None))
        self.CommandTable_RD.setSortingEnabled(__sortingEnabled15)

        self.label_36.setText(QCoreApplication.translate("Form", u"Set the order of the panel,  set the button size for each button or disable a button.\n"
"", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.RibbonDesign), QCoreApplication.translate("Form", u"Ribbon design", None))
        self.ResetJson.setText(QCoreApplication.translate("Form", u"Reset", None))
        self.Cancel.setText(QCoreApplication.translate("Form", u"Close", None))
#if QT_CONFIG(shortcut)
        self.Cancel.setShortcut(QCoreApplication.translate("Form", u"Esc", None))
#endif // QT_CONFIG(shortcut)
        self.label_14.setText(QCoreApplication.translate("Form", u"<html><head/><body><p><span style=\" font-style:italic;\">Reload workbenches. Be aware, this may take a while!</span></p></body></html>", None))
        self.LoadWB.setText("")
        self.TimeStamp_Reloaded.setText(QCoreApplication.translate("Form", u"Last reloaded on: -", None))
        self.RestoreJson.setText(QCoreApplication.translate("Form", u"Restore", None))
        self.Close.setText(QCoreApplication.translate("Form", u"Save and restart", None))
        self.SaveCurrentLayout.setText(QCoreApplication.translate("Form", u"Save current layout and restart", None))
    # retranslateUi

