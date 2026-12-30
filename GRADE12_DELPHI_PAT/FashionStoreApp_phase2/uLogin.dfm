object frmLogin: TfrmLogin
  Left = 0
  Top = 0
  Caption = 'Crown Collective - Login'
  ClientHeight = 560
  ClientWidth = 820
  Color = clMedGray
  Font.Charset = DEFAULT_CHARSET
  Font.Color = clWindowText
  Font.Height = -12
  Font.Name = 'Segoe UI'
  Font.Style = []
  Position = poScreenCenter
  WindowState = wsMaximized
  TextHeight = 15
  object pnlHeader: TPanel
    Left = 0
    Top = 0
    Width = 820
    Height = 90
    Align = alTop
    BevelOuter = bvNone
    Color = clBlack
    ParentBackground = False
    TabOrder = 0
    ExplicitWidth = 814
    object lblTitle: TLabel
      Left = 24
      Top = 28
      Width = 235
      Height = 32
      Caption = 'CROWN COLLECTIVE'
      Font.Charset = DEFAULT_CHARSET
      Font.Color = clWhite
      Font.Height = -24
      Font.Name = 'Segoe UI'
      Font.Style = [fsBold]
      ParentFont = False
    end
  end
  object PageControl1: TPageControl
    Left = 210
    Top = 130
    Width = 400
    Height = 340
    ActivePage = tsLogin
    TabOrder = 1
    object tsLogin: TTabSheet
      Caption = 'Login'
      object lblLoginEmail: TLabel
        Left = 24
        Top = 24
        Width = 29
        Height = 15
        Caption = 'Email'
      end
      object lblLoginPass: TLabel
        Left = 24
        Top = 84
        Width = 50
        Height = 15
        Caption = 'Password'
      end
      object edtLoginEmail: TEdit
        Left = 24
        Top = 44
        Width = 340
        Height = 23
        TabOrder = 0
      end
      object edtLoginPass: TEdit
        Left = 24
        Top = 104
        Width = 340
        Height = 23
        PasswordChar = '*'
        TabOrder = 1
      end
      object btnLogin: TButton
        Left = 24
        Top = 160
        Width = 340
        Height = 36
        Caption = 'Log In'
        TabOrder = 2
        OnClick = btnLoginClick
      end
    end
    object tsRegister: TTabSheet
      Caption = 'Create Account'
      ImageIndex = 1
      object lblRegName: TLabel
        Left = 24
        Top = 16
        Width = 54
        Height = 15
        Caption = 'Full Name'
      end
      object lblRegEmail: TLabel
        Left = 24
        Top = 68
        Width = 29
        Height = 15
        Caption = 'Email'
      end
      object lblRegPass: TLabel
        Left = 24
        Top = 120
        Width = 50
        Height = 15
        Caption = 'Password'
      end
      object lblRegConfirm: TLabel
        Left = 24
        Top = 172
        Width = 97
        Height = 15
        Caption = 'Confirm Password'
      end
      object edtRegName: TEdit
        Left = 24
        Top = 36
        Width = 340
        Height = 23
        TabOrder = 0
      end
      object edtRegEmail: TEdit
        Left = 24
        Top = 88
        Width = 340
        Height = 23
        TabOrder = 1
      end
      object edtRegPass: TEdit
        Left = 24
        Top = 140
        Width = 340
        Height = 23
        PasswordChar = '*'
        TabOrder = 2
      end
      object edtRegConfirm: TEdit
        Left = 24
        Top = 192
        Width = 340
        Height = 23
        PasswordChar = '*'
        TabOrder = 3
      end
      object btnRegister: TButton
        Left = 24
        Top = 240
        Width = 340
        Height = 36
        Caption = 'Create Account'
        TabOrder = 4
        OnClick = btnRegisterClick
      end
    end
  end
end
