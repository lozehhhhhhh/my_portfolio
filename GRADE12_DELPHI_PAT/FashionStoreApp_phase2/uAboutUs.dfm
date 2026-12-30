object frmAboutUs: TfrmAboutUs
  Left = 0
  Top = 0
  Caption = 'About Crown Collective'
  ClientHeight = 400
  ClientWidth = 560
  Color = clMedGray
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  Position = poScreenCenter
  PixelsPerInch = 96
  TextHeight = 15
  object pnlTop: TPanel
    Left = 0
    Top = 0
    Width = 560
    Height = 50
    Align = alTop
    BevelOuter = bvNone
    Color = clBlack
    ParentBackground = False
    TabOrder = 0
    object lblTitle: TLabel
      Left = 16
      Top = 12
      Width = 100
      Height = 25
      Caption = 'About Us'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -18
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentFont = False
    end
  end
  object memAbout: TMemo
    Left = 16
    Top = 66
    Width = 528
    Height = 280
    BorderStyle = bsNone
    Color = clMedGray
    Lines.Strings = (
      'Crown Collective is a fashion retailer bringing together streetwear, '
      'formal wear, casual essentials and accessories under one roof.'
      ''
      'This application demonstrates a simple online store built in Delphi, '
      'backed by a Microsoft Access database, featuring account registration, '
      'a searchable and sortable catalogue, a shopping cart, checkout with '
      'automatic receipt generation, and an admin panel for full item '
      'management and sales reporting.')
    ReadOnly = True
    TabOrder = 1
    WordWrap = True
  end
  object btnClose: TButton
    Left = 448
    Top = 356
    Width = 96
    Height = 30
    Caption = 'Close'
    ModalResult = 1
    TabOrder = 2
  end
end
