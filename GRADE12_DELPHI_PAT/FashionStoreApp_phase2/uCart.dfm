object frmCart: TfrmCart
  Left = 0
  Top = 0
  Caption = 'Your Cart'
  ClientHeight = 500
  ClientWidth = 700
  Color = clMedGray
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  Position = poScreenCenter
  OnShow = FormShow
  TextHeight = 15
  object lblTotal: TLabel
    Left = 16
    Top = 400
    Width = 135
    Height = 20
    Caption = 'Grand Total: R 0.00'
    Font.Charset = DEFAULT_CHARSET
    Font.Color = clWindowText
    Font.Height = -15
    Font.Name = 'Segoe UI'
    Font.Style = [fsBold]
    ParentFont = False
  end
  object pnlTop: TPanel
    Left = 0
    Top = 0
    Width = 700
    Height = 50
    Align = alTop
    BevelOuter = bvNone
    Color = clBlack
    ParentBackground = False
    TabOrder = 0
    ExplicitWidth = 694
    object lblTitle: TLabel
      Left = 16
      Top = 12
      Width = 79
      Height = 25
      Caption = 'Your Cart'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -18
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentFont = False
    end
  end
  object sgCart: TStringGrid
    Left = 0
    Top = 50
    Width = 700
    Height = 450
    Align = alClient
    DefaultRowHeight = 22
    FixedCols = 0
    RowCount = 2
    Options = [goFixedVertLine, goFixedHorzLine, goVertLine, goHorzLine, goRangeSelect, goRowSelect]
    TabOrder = 1
    ExplicitWidth = 694
    ExplicitHeight = 433
    ColWidths = (
      220
      80
      60
      110
      120)
  end
  object edtNewQty: TEdit
    Left = 16
    Top = 430
    Width = 60
    Height = 23
    TabOrder = 2
    Text = '1'
  end
  object btnUpdateQty: TButton
    Left = 90
    Top = 429
    Width = 110
    Height = 25
    Caption = 'Update Qty'
    TabOrder = 3
    OnClick = btnUpdateQtyClick
  end
  object btnRemove: TButton
    Left = 210
    Top = 429
    Width = 90
    Height = 25
    Caption = 'Remove'
    TabOrder = 4
    OnClick = btnRemoveClick
  end
  object btnCheckout: TButton
    Left = 420
    Top = 429
    Width = 130
    Height = 27
    Caption = 'Checkout'
    TabOrder = 5
    OnClick = btnCheckoutClick
  end
  object btnClose: TButton
    Left = 560
    Top = 429
    Width = 120
    Height = 27
    Caption = 'Continue Shopping'
    ModalResult = 2
    TabOrder = 6
  end
end
