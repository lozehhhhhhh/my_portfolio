object frmCheckout: TfrmCheckout
  Left = 0
  Top = 0
  Caption = 'Checkout'
  ClientHeight = 520
  ClientWidth = 600
  Color = clMedGray
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  Position = poScreenCenter
  OnShow = FormShow
  TextHeight = 15
  object lblAddress: TLabel
    Left = 16
    Top = 66
    Width = 87
    Height = 15
    Caption = 'Delivery Address'
  end
  object lblSummary: TLabel
    Left = 16
    Top = 170
    Width = 84
    Height = 15
    Caption = 'Order Summary'
  end
  object lblTotal: TLabel
    Left = 16
    Top = 424
    Width = 88
    Height = 20
    Caption = 'Total: R 0.00'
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
    Width = 600
    Height = 50
    Align = alTop
    BevelOuter = bvNone
    Color = clBlack
    ParentBackground = False
    TabOrder = 0
    ExplicitWidth = 594
    object lblTitle: TLabel
      Left = 16
      Top = 12
      Width = 80
      Height = 25
      Caption = 'Checkout'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -18
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentFont = False
    end
  end
  object memAddress: TMemo
    Left = 16
    Top = 86
    Width = 560
    Height = 70
    TabOrder = 1
  end
  object memSummary: TMemo
    Left = 16
    Top = 190
    Width = 560
    Height = 220
    ReadOnly = True
    TabOrder = 2
  end
  object btnPlaceOrder: TButton
    Left = 340
    Top = 460
    Width = 130
    Height = 30
    Caption = 'Place Order'
    TabOrder = 3
    OnClick = btnPlaceOrderClick
  end
  object btnCancel: TButton
    Left = 480
    Top = 460
    Width = 96
    Height = 30
    Caption = 'Cancel'
    ModalResult = 2
    TabOrder = 4
  end
end
