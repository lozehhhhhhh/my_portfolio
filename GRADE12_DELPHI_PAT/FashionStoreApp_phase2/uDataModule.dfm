object dmMain: TdmMain
  Height = 480
  Width = 750
  PixelsPerInch = 144
  object Conn: TADOConnection
    ConnectionString = 
      'Provider=Microsoft.Jet.OLEDB.4.0;Data Source=C:\Users\aaa\Deskto' +
      'p\THOBEJANE_MALOSE_GRADE12_PAT\FashionStoreApp_phase2\Database\f' +
      'ashionStore.mdb;Mode=ReadWrite;Persist Security Info=False'
    LoginPrompt = False
    Provider = 'Microsoft.Jet.OLEDB.4.0'
    Left = 36
    Top = 36
  end
  object qryUsers: TADOQuery
    Connection = Conn
    Parameters = <>
    Left = 201
    Top = 36
  end
  object qryOrderItems: TADOQuery
    Connection = Conn
    Parameters = <>
    Left = 366
    Top = 306
  end
  object qryLookup: TADOQuery
    Connection = Conn
    Parameters = <>
    Left = 531
    Top = 306
  end
  object qryItems: TADOQuery
    Connection = Conn
    Parameters = <>
    Left = 531
    Top = 36
  end
  object dsItems: TDataSource
    DataSet = qryItems
    Left = 36
    Top = 126
  end
  object qryAdminItems: TADOQuery
    Connection = Conn
    Parameters = <>
    Left = 201
    Top = 126
  end
  object dsAdminItems: TDataSource
    DataSet = qryAdminItems
    Left = 366
    Top = 126
  end
  object qryItemSizes: TADOQuery
    Connection = Conn
    Parameters = <>
    Left = 531
    Top = 126
  end
  object dsItemSizes: TDataSource
    DataSet = qryItemSizes
    Left = 36
    Top = 216
  end
  object qryCart: TADOQuery
    Connection = Conn
    Parameters = <>
    Left = 201
    Top = 216
  end
  object dsCart: TDataSource
    DataSet = qryCart
    Left = 366
    Top = 216
  end
  object qryOrders: TADOQuery
    Connection = Conn
    Parameters = <>
    Left = 531
    Top = 216
  end
end
