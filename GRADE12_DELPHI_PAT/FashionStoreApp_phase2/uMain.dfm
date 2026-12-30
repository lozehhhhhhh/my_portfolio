object frmMain: TfrmMain
  Left = 0
  Top = 0
  Caption = 'Crown Collective - Catalogue'
  ClientHeight = 640
  ClientWidth = 1024
  Color = clMedGray
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  Position = poScreenCenter
  WindowState = wsMaximized
  OnCreate = FormCreate
  TextHeight = 15
  object lblSize: TLabel
    Left = 24
    Top = 560
    Width = 20
    Height = 15
    Caption = 'Size'
  end
  object lblQty: TLabel
    Left = 24
    Top = 592
    Width = 19
    Height = 15
    Caption = 'Qty'
  end
  object pnlTop: TPanel
    Left = 0
    Top = 0
    Width = 1024
    Height = 130
    Align = alTop
    BevelOuter = bvNone
    Color = clBlack
    ParentBackground = False
    TabOrder = 0
    ExplicitWidth = 1018
    object lblTitle: TLabel
      Left = 24
      Top = 16
      Width = 194
      Height = 28
      Caption = 'CROWN COLLECTIVE'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -20
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentFont = False
    end
    object lblWelcome: TLabel
      Left = 24
      Top = 50
      Width = 50
      Height = 15
      Caption = 'Welcome'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -12
      Font.Name = 'Segoe UI'
      Font.Style = []
      ParentFont = False
    end
    object cboCategory: TComboBox
      Left = 24
      Top = 80
      Width = 180
      Height = 23
      Style = csDropDownList
      ItemIndex = 0
      TabOrder = 0
      Text = 'All Categories'
      Items.Strings = (
        'All Categories'
        'Streetwear'
        'Formal'
        'Casual'
        'Accessories')
    end
    object cboSort: TComboBox
      Left = 220
      Top = 80
      Width = 150
      Height = 23
      Style = csDropDownList
      ItemIndex = 0
      TabOrder = 1
      Text = 'A-Z'
      Items.Strings = (
        'A-Z'
        'Z-A')
    end
    object btnFilter: TButton
      Left = 390
      Top = 79
      Width = 90
      Height = 25
      Caption = 'Filter'
      TabOrder = 2
      OnClick = btnFilterClick
    end
    object btnCart: TButton
      Left = 700
      Top = 79
      Width = 70
      Height = 25
      Caption = 'Cart'
      TabOrder = 3
      OnClick = btnCartClick
    end
    object btnAdmin: TButton
      Left = 780
      Top = 79
      Width = 70
      Height = 25
      Caption = 'Admin'
      TabOrder = 4
      Visible = False
      OnClick = btnAdminClick
    end
    object btnAbout: TButton
      Left = 860
      Top = 79
      Width = 70
      Height = 25
      Caption = 'About Us'
      TabOrder = 5
      OnClick = btnAboutClick
    end
    object btnLogout: TButton
      Left = 940
      Top = 79
      Width = 60
      Height = 25
      Caption = 'Logout'
      TabOrder = 6
      OnClick = btnLogoutClick
    end
  end
  object pnlImage: TPanel
    Left = 764
    Top = 130
    Width = 260
    Height = 510
    Align = alRight
    BevelOuter = bvNone
    Color = clMedGray
    ParentBackground = False
    TabOrder = 5
    ExplicitLeft = 758
    ExplicitHeight = 493
    object lblImageHint: TLabel
      Left = 24
      Top = 16
      Width = 168
      Height = 15
      Caption = 'Select an item to preview it here'
    end
    object imgSelected: TImage
      Left = 20
      Top = 44
      Width = 220
      Height = 300
      Center = True
      Proportional = True
      Stretch = True
    end
    object memItemDetails: TMemo
      Left = 20
      Top = 352
      Width = 220
      Height = 90
      TabStop = False
      BorderStyle = bsNone
      Color = clMedGray
      ReadOnly = True
      ScrollBars = ssVertical
      TabOrder = 0
    end
  end
  object dbgItems: TDBGrid
    Left = 0
    Top = 130
    Width = 764
    Height = 510
    Align = alClient
    DataSource = dmMain.dsItems
    Options = [dgTitles, dgIndicator, dgColumnResize, dgColLines, dgRowLines, dgTabs, dgRowSelect]
    ReadOnly = True
    TabOrder = 1
    TitleFont.Charset = DEFAULT_CHARSET
    TitleFont.Color = clWindowText
    TitleFont.Height = -12
    TitleFont.Name = 'Segoe UI'
    TitleFont.Style = []
    OnCellClick = dbgItemsCellClick
    Columns = <
      item
        Expanded = False
        FieldName = 'ItemName'
        Title.Caption = 'Item'
        Width = 350
        Visible = True
      end
      item
        Expanded = False
        FieldName = 'Price'
        Width = 140
        Visible = True
      end>
  end
  object cboSize: TComboBox
    Left = 60
    Top = 556
    Width = 220
    Height = 23
    Style = csDropDownList
    TabOrder = 2
    Items.Strings = (
      'S'
      'M'
      'L'
      'XL'
      'One Size')
  end
  object edtQty: TEdit
    Left = 60
    Top = 588
    Width = 60
    Height = 23
    TabOrder = 3
    Text = '1'
  end
  object btnAddToCart: TButton
    Left = 140
    Top = 587
    Width = 140
    Height = 27
    Caption = 'Add to Cart'
    TabOrder = 4
    OnClick = btnAddToCartClick
  end
end
