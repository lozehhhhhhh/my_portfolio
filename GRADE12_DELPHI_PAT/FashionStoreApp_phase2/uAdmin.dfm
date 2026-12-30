object frmAdmin: TfrmAdmin
  Left = 0
  Top = 0
  Caption = 'Admin Panel'
  ClientHeight = 540
  ClientWidth = 1000
  Color = clMedGray
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  Position = poScreenCenter
  OnShow = FormShow
  TextHeight = 15
  object lblSizesHeader: TLabel
    Left = 16
    Top = 300
    Width = 112
    Height = 15
    Caption = 'Sizes for every item'
    Font.Charset = DEFAULT_CHARSET
    Font.Color = clWindowText
    Font.Height = -12
    Font.Name = 'Segoe UI'
    Font.Style = [fsBold]
    ParentFont = False
  end
  object lblSizeName: TLabel
    Left = 16
    Top = 480
    Width = 20
    Height = 15
    Caption = 'Size'
  end
  object lblSizeStock: TLabel
    Left = 130
    Top = 480
    Width = 51
    Height = 15
    Caption = 'Stock Qty'
  end
  object lblName: TLabel
    Left = 640
    Top = 60
    Width = 59
    Height = 15
    Caption = 'Item Name'
  end
  object lblCategory: TLabel
    Left = 640
    Top = 112
    Width = 48
    Height = 15
    Caption = 'Category'
  end
  object lblDescription: TLabel
    Left = 640
    Top = 164
    Width = 60
    Height = 15
    Caption = 'Description'
  end
  object lblPrice: TLabel
    Left = 640
    Top = 254
    Width = 26
    Height = 15
    Caption = 'Price'
  end
  object lblImage: TLabel
    Left = 640
    Top = 306
    Width = 107
    Height = 15
    Caption = 'Image File (in PICS\)'
  end
  object pnlTop: TPanel
    Left = 0
    Top = 0
    Width = 1000
    Height = 50
    Align = alTop
    BevelOuter = bvNone
    Color = clBlack
    ParentBackground = False
    TabOrder = 0
    ExplicitWidth = 994
    object lblTitle: TLabel
      Left = 16
      Top = 12
      Width = 108
      Height = 25
      Caption = 'Admin Panel'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -18
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentFont = False
    end
  end
  object dbgAdminItems: TDBGrid
    Left = 0
    Top = 50
    Width = 620
    Height = 240
    DataSource = dmMain.dsAdminItems
    Options = [dgTitles, dgIndicator, dgColumnResize, dgColLines, dgRowLines, dgTabs, dgRowSelect]
    ReadOnly = True
    TabOrder = 1
    TitleFont.Charset = DEFAULT_CHARSET
    TitleFont.Color = clWindowText
    TitleFont.Height = -12
    TitleFont.Name = 'Segoe UI'
    TitleFont.Style = []
    OnCellClick = dbgAdminItemsCellClick
    Columns = <
      item
        Expanded = False
        FieldName = 'ItemID'
        Title.Caption = 'ID'
        Width = 40
        Visible = True
      end
      item
        Expanded = False
        FieldName = 'ItemName'
        Title.Caption = 'Name'
        Width = 220
        Visible = True
      end
      item
        Expanded = False
        FieldName = 'Price'
        Width = 100
        Visible = True
      end>
  end
  object dbgSizes: TDBGrid
    Left = 0
    Top = 320
    Width = 620
    Height = 150
    DataSource = dmMain.dsItemSizes
    Options = [dgTitles, dgIndicator, dgColumnResize, dgColLines, dgRowLines, dgTabs, dgRowSelect]
    ReadOnly = True
    TabOrder = 2
    TitleFont.Charset = DEFAULT_CHARSET
    TitleFont.Color = clWindowText
    TitleFont.Height = -12
    TitleFont.Name = 'Segoe UI'
    TitleFont.Style = []
    OnCellClick = dbgSizesCellClick
    Columns = <
      item
        Expanded = False
        FieldName = 'ItemName'
        Title.Caption = 'Item'
        Width = 260
        Visible = True
      end
      item
        Expanded = False
        FieldName = 'Size'
        Width = 100
        Visible = True
      end
      item
        Expanded = False
        FieldName = 'StockQty'
        Title.Caption = 'Stock Qty'
        Width = 100
        Visible = True
      end>
  end
  object edtSizeName: TEdit
    Left = 16
    Top = 500
    Width = 100
    Height = 23
    TabOrder = 3
  end
  object edtSizeStock: TEdit
    Left = 130
    Top = 500
    Width = 100
    Height = 23
    TabOrder = 4
  end
  object btnAddSize: TButton
    Left = 244
    Top = 499
    Width = 100
    Height = 25
    Caption = 'Add Size'
    TabOrder = 5
    OnClick = btnAddSizeClick
  end
  object btnUpdateSize: TButton
    Left = 352
    Top = 499
    Width = 120
    Height = 25
    Caption = 'Update Size'
    TabOrder = 6
    OnClick = btnUpdateSizeClick
  end
  object btnDeleteSize: TButton
    Left = 480
    Top = 499
    Width = 120
    Height = 25
    Caption = 'Delete Size'
    TabOrder = 7
    OnClick = btnDeleteSizeClick
  end
  object edtName: TEdit
    Left = 640
    Top = 80
    Width = 340
    Height = 23
    TabOrder = 8
  end
  object cboCategory: TComboBox
    Left = 640
    Top = 132
    Width = 340
    Height = 23
    Style = csDropDownList
    TabOrder = 9
    Items.Strings = (
      'Streetwear'
      'Formal'
      'Casual'
      'Accessories')
  end
  object memDescription: TMemo
    Left = 640
    Top = 184
    Width = 340
    Height = 60
    TabOrder = 10
  end
  object edtPrice: TEdit
    Left = 640
    Top = 274
    Width = 160
    Height = 23
    TabOrder = 11
  end
  object edtImage: TEdit
    Left = 640
    Top = 326
    Width = 340
    Height = 23
    TabOrder = 12
  end
  object btnAdd: TButton
    Left = 640
    Top = 366
    Width = 80
    Height = 27
    Caption = 'Add'
    TabOrder = 13
    OnClick = btnAddClick
  end
  object btnUpdate: TButton
    Left = 726
    Top = 366
    Width = 80
    Height = 27
    Caption = 'Update'
    TabOrder = 14
    OnClick = btnUpdateClick
  end
  object btnDelete: TButton
    Left = 812
    Top = 366
    Width = 80
    Height = 27
    Caption = 'Delete'
    TabOrder = 15
    OnClick = btnDeleteClick
  end
  object btnClear: TButton
    Left = 898
    Top = 366
    Width = 82
    Height = 27
    Caption = 'Clear'
    TabOrder = 16
    OnClick = btnClearClick
  end
  object btnClose: TButton
    Left = 898
    Top = 8
    Width = 90
    Height = 27
    Caption = 'Close'
    ModalResult = 2
    TabOrder = 17
  end
end
